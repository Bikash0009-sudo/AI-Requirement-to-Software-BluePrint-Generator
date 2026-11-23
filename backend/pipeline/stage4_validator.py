"""Validation and repair engine for cross-layer consistency.

This module provides a `Validator` class that runs a set of checks against
`SystemDesignOutput` (the design produced by Stage 2/3) and the `IntentOutput`
from Stage 1. It produces a `ValidationResult` with structured issues,
warnings, suggested and applied auto-fixes, and a numeric consistency score.

Design goals:
- Clear, testable rule implementations
- Safe automatic repairs where low-risk
- Audit trail of applied fixes
- Extensible: new rules can be added as methods starting with `rule_`
"""

from typing import List, Optional, Dict, Any
import logging
import uuid
from copy import deepcopy

from backend.models.schemas import (
    SystemDesignOutput,
    ValidationResult,
    ValidationIssue,
    ScoreBreakdown,
    IntentOutput,
    DBTable,
    DBField,
    APIEndpoint,
    UIComponent,
)

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Keys that are part of the API response envelope / pagination metadata.
# They are NEVER database entity fields and must be excluded from all
# field-level validation checks, including rule_invalid_field_references.
_API_METADATA_KEYS: frozenset = frozenset({
    "data",
    "items",
    "results",
    "total",
    "count",
    "page",
    "per_page",
    "limit",
    "offset",
    "success",
    "message",
    "status",
    "error",
    "errors",
    "meta",
    "links",
    "next",
    "previous",
    "cursor",
})


class Validator:
    """Run validations and apply safe repairs to a SystemDesignOutput.

    Usage:
        v = Validator()
        result = v.run(intent, design)

    The validator mutates `design` in-place for safe auto-fixes and returns the
    `ValidationResult` describing what was found and applied.
    """

    def __init__(self) -> None:
        self.issues: List[ValidationIssue] = []
        self.warnings: List[ValidationIssue] = []
        self.auto_fixes: List[str] = []

    # --- Helpers -----------------------------------------------------------------
    def _make_id(self) -> str:
        return uuid.uuid4().hex

    def _issue(self, message: str, severity: str = "error", location: Optional[str] = None, suggestion: Optional[str] = None, details: Optional[Dict[str, Any]] = None) -> ValidationIssue:
        issue = ValidationIssue(id=self._make_id(), message=message, severity=severity, location=location, suggestion=suggestion, details=details)
        if severity == "error":
            self.issues.append(issue)
            logger.error(message)
        elif severity == "warning":
            self.warnings.append(issue)
            logger.warning(message)
        else:
            # info
            self.warnings.append(issue)
            logger.info(message)
        return issue

    def _find_table(self, design: SystemDesignOutput, table_name: str) -> Optional[DBTable]:
        name = self._normalize_name(table_name)
        for t in design.db_tables:
            if self._normalize_name(t.name) == name:
                return t
            if self._singularize(t.name) == self._singularize(name):
                return t
        return None

    def _normalize_name(self, value: str) -> str:
        return "".join(ch.lower() if ch.isalnum() else "_" for ch in value).strip("_")

    def _singularize(self, value: str) -> str:
        name = self._normalize_name(value)
        if name.endswith("ies") and len(name) > 3:
            return name[:-3] + "y"
        if name.endswith("sses"):
            return name[:-2]
        if name.endswith("s") and not name.endswith("ss") and len(name) > 1:
            return name[:-1]
        return name

    def _pluralize(self, value: str) -> str:
        name = self._normalize_name(value)
        if not name:
            return name
        if name.endswith("s"):
            return name
        if name.endswith("y") and len(name) > 1 and name[-2] not in "aeiou":
            return name[:-1] + "ies"
        return name + "s"

    def _table_aliases(self, value: str) -> List[str]:
        normalized = self._normalize_name(value)
        singular = self._singularize(normalized)
        plural = self._pluralize(normalized)
        aliases = [normalized, singular, plural]
        return list(dict.fromkeys(alias for alias in aliases if alias))

    def _relationship_lookup(self, design: SystemDesignOutput) -> Dict[tuple, str]:
        lookup: Dict[tuple, str] = {}
        for relationship in getattr(design, "relationships", []) or []:
            lookup[(self._normalize_name(relationship.source_table), self._normalize_name(relationship.source_field))] = self._normalize_name(relationship.target_table)
        return lookup

    def _infer_relationship_target(self, field_name: str, design: SystemDesignOutput) -> Optional[str]:
        normalized = self._normalize_name(field_name)
        alias_map = {
            "owner_id": "users",
            "assigned_user_id": "users",
            "created_by_id": "users",
            "updated_by_id": "users",
            "user_id": "users",
            "author_id": "users",
            "manager_id": "users",
            "doctor_id": "doctors",
            "patient_id": "patients",
            "teacher_id": "teachers",
            "student_id": "students",
        }
        if normalized in alias_map:
            return alias_map[normalized]

        if normalized.endswith("_id"):
            base = normalized[:-3]
            for candidate in [base, self._pluralize(base), self._singularize(base)]:
                if self._find_table(design, candidate):
                    return self._find_table(design, candidate).name
            return self._pluralize(base)
        return None

    def _ensure_table(self, design: SystemDesignOutput, table_name: str) -> DBTable:
        """Create a minimal DBTable if it doesn't exist and record auto-fix."""
        existing = self._find_table(design, table_name)
        if existing:
            return existing
        tbl_name = self._pluralize(table_name)
        tbl = DBTable(name=tbl_name, fields=[
            DBField(name="id", type="uuid", required=True, unique=True),
            DBField(name="created_at", type="timestamp", required=True),
            DBField(name="name", type="string", required=False),
        ])
        design.db_tables.append(tbl)
        fix = f"Auto-added DB table '{tbl_name}' with minimal fields"
        self.auto_fixes.append(fix)
        logger.info(fix)
        return tbl

    def _find_endpoint(self, design: SystemDesignOutput, method: str, path: str) -> Optional[APIEndpoint]:
        for ep in design.api_endpoints:
            if ep.method.upper() == method.upper() and ep.path == path:
                return ep
        return None

    # --- Rule implementations ---------------------------------------------------
    def rule_missing_tables_for_endpoints(self, intent: IntentOutput, design: SystemDesignOutput) -> None:
        """1. Missing database tables referenced by API endpoints

        Why: API endpoints must map to persistent storage. If an endpoint
        references a table that doesn't exist, the generated app will fail.
        """
        for ep in list(design.api_endpoints):
            # infer table name: /api/{table}/... -> parts[1]
            parts = ep.path.strip("/").split("/")
            if len(parts) >= 2 and parts[0] == "api":
                table_name = parts[1]
                if not self._find_table(design, table_name):
                    msg = f"API endpoint '{ep.method} {ep.path}' references missing table '{table_name}'"
                    suggestion = f"Add a DB table named '{table_name}' or remove/adjust the endpoint"
                    self._issue(msg, severity="error", location=ep.path, suggestion=suggestion)
                    # safe auto-fix: add minimal table
                    self._ensure_table(design, table_name)

    def rule_missing_api_for_ui_actions(self, intent: IntentOutput, design: SystemDesignOutput) -> None:
        """2. Missing API endpoints required by UI actions

        Why: UI components expect backend endpoints for actions; missing
        endpoints make the UI non-functional.
        """
        for comp in design.ui_components:
            # guess entity from component name, e.g., TasksList -> tasks
            # fallback: iterate through known tables
            entity_candidates = [t.name for t in design.db_tables]
            target = None
            for cand in entity_candidates:
                if cand.lower() in comp.name.lower():
                    target = cand
                    break
            if not target and entity_candidates:
                target = entity_candidates[0]

            if not target:
                self._issue(f"UI component '{comp.name}' cannot be mapped to any DB table", severity="warning", location=comp.name, suggestion="Create appropriate DB table or rename component")
                continue

            base = f"/api/{target}"
            # required mappings for common actions
            required = []
            for action in comp.actions:
                a = action.lower()
                if a in ("create", "submit"):
                    required.append(("POST", base))
                if a in ("list", "view"):
                    required.append(("GET", base))
                if a in ("delete", "remove"):
                    required.append(("DELETE", base + "/{id}"))
                if a in ("edit", "update"):
                    required.append(("PUT", base + "/{id}"))

            for method, path in required:
                if not self._find_endpoint(design, method, path):
                    msg = f"UI component '{comp.name}' action requires endpoint {method} {path}"
                    self._issue(msg, severity="warning", location=comp.name, suggestion=f"Add endpoint {method} {path}")
                    # safe auto-fix: add endpoint using table fields if available
                    table = self._find_table(design, target)
                    response_fields = {"items": [f.name for f in table.fields]} if table else {"items": []}
                    new_ep = APIEndpoint(method=method, path=path, description=f"Auto-added for UI {comp.name}", request_body={"type": "object"} if method in ("POST","PUT") else None, response_schema=response_fields)
                    design.api_endpoints.append(new_ep)
                    fix = f"Auto-added endpoint {method} {path} for UI component '{comp.name}'"
                    self.auto_fixes.append(fix)

    def rule_auth_consistency(self, intent: IntentOutput, design: SystemDesignOutput) -> None:
        """3. Authentication inconsistencies

        Why: If intent requests auth, the design must include auth_strategy
        and a users/accounts table.
        """
        if intent.auth_required:
            if not design.auth_strategy or design.auth_strategy.lower() == "none":
                self._issue("Intent requires authentication but design has no auth strategy", severity="error", suggestion="Set an auth_strategy (e.g., 'jwt') in design")
                # auto-fix: set jwt
                design.auth_strategy = "jwt"
                fix = "Auto-set auth_strategy to 'jwt'"
                self.auto_fixes.append(fix)

            if not any(t.name.lower() in ("users", "accounts") for t in design.db_tables):
                self._issue("Auth required but no users/accounts table present", severity="error", suggestion="Add 'users' table with email/password fields")
                # auto-fix: add users table
                users = self._ensure_table(design, "users")
                # enhance users table with typical auth fields if not present
                existing_field_names = {f.name for f in users.fields}
                if "email" not in existing_field_names:
                    users.fields.append(DBField(name="email", type="string", required=True, unique=True))
                if "password" not in existing_field_names:
                    users.fields.append(DBField(name="password", type="string", required=True))
                self.auto_fixes.append("Added 'users' table with email/password fields")

    def rule_duplicates(self, intent: IntentOutput, design: SystemDesignOutput) -> None:
        """4. Duplicate entities, tables, or endpoints

        Why: Duplicates indicate a generation bug and lead to ambiguity.
        """
        # duplicate tables
        seen = {}
        for t in design.db_tables[:]:
            key = t.name.lower()
            if key in seen:
                self._issue(f"Duplicate DB table name '{t.name}'", severity="error", suggestion="Merge or remove duplicate tables")
            else:
                seen[key] = t

        # duplicate endpoints (exact method+path)
        seen_eps = set()
        to_remove = []
        for ep in design.api_endpoints:
            key = (ep.method.upper(), ep.path)
            if key in seen_eps:
                # safe auto-fix: remove exact duplicate
                to_remove.append(ep)
                fix = f"Removed duplicate endpoint {ep.method} {ep.path}"
                self.auto_fixes.append(fix)
                logger.info(fix)
            else:
                seen_eps.add(key)
        for ep in to_remove:
            design.api_endpoints.remove(ep)

    def rule_invalid_field_references(self, intent: IntentOutput, design: SystemDesignOutput) -> None:
        """5. Invalid field references in API schemas compared to DB tables

        Why: API schemas that reference non-existent DB fields will break runtime code.

        Note: API response wrapper / pagination keys such as 'data', 'total',
        'page', 'per_page', 'success', 'message', etc. are metadata and are
        NOT database entity fields.  They are explicitly excluded from this
        check via _API_METADATA_KEYS so that realistic list responses like
        {"data": [...], "total": 100, "page": 1, "per_page": 20} and DELETE
        responses like {"success": true, "message": "deleted"} do not
        generate spurious errors or auto-add bogus columns to tables.
        """
        for ep in design.api_endpoints:
            # Only inspect endpoints that map directly to a resource table.
            # Skip business/action endpoints (those with path segments beyond
            # the two-segment /api/{table} prefix that contain a verb or extra
            # path param after the resource name, e.g. /api/tasks/{id}/assign).
            parts = ep.path.strip("/").split("/")
            if len(parts) < 2 or parts[0] != "api":
                continue

            table_name = parts[1]
            # Skip if the second segment contains a path param (e.g. {id})
            if "{" in table_name:
                continue

            table = self._find_table(design, table_name)
            if not table:
                continue

            # ----------------------------------------------------------------
            # Collect declared entity-level response field names.
            # We must NOT treat metadata wrapper keys as field names.
            # ----------------------------------------------------------------
            declared: list = []
            schema = ep.response_schema

            if not isinstance(schema, dict):
                continue

            if "items" in schema and isinstance(schema["items"], list):
                # Old flat-list format: {"items": ["id", "name", ...]}
                # Only include items that look like field names (strings),
                # and that are not themselves metadata keys.
                declared = [
                    str(x) for x in schema["items"]
                    if isinstance(x, str) and x not in _API_METADATA_KEYS
                ]
            elif "data" in schema:
                # Paginated list format: {"data": [{...}], "total": 100, ...}
                # The entity fields live *inside* the first element of the
                # data array, NOT in the top-level keys.
                data_val = schema["data"]
                if isinstance(data_val, list) and len(data_val) > 0 and isinstance(data_val[0], dict):
                    # Extract keys from the first example object
                    declared = [
                        k for k in data_val[0].keys()
                        if k not in _API_METADATA_KEYS
                    ]
                # else: data is empty list or non-dict — nothing to validate
            else:
                # Entity-level response (single object, create/update/get-by-id).
                # Filter out all envelope/metadata keys before checking.
                declared = [
                    k for k in schema.keys()
                    if k not in _API_METADATA_KEYS
                ]

            # ----------------------------------------------------------------
            # Validate only the entity payload fields against the DB table.
            # ----------------------------------------------------------------
            table_field_names = {f.name for f in table.fields}
            for fld in declared:
                if fld not in table_field_names:
                    msg = (
                        f"Endpoint {ep.method} {ep.path} references missing field "
                        f"'{fld}' in table '{table.name}'"
                    )
                    suggestion = (
                        f"Add field '{fld}' to table '{table.name}' "
                        f"or adjust the endpoint schema"
                    )
                    self._issue(
                        msg, severity="error",
                        location=ep.path, suggestion=suggestion,
                    )
                    # Safe auto-fix: add the missing entity field
                    table.fields.append(DBField(name=fld, type="string", required=False))
                    fix = f"Auto-added field '{fld}' to table '{table.name}'"
                    self.auto_fixes.append(fix)

    def rule_missing_crud(self, intent: IntentOutput, design: SystemDesignOutput) -> None:
        """6. Missing CRUD operations for major entities

        Why: For major entities (from intent) ensure minimal CRUD endpoints exist.
        """
        major = [self._pluralize(ent) for ent in intent.data_entities]
        for entity in major:
            # require GET list and POST create
            list_exists = any(ep.method.upper() == "GET" and ep.path == f"/api/{entity}" for ep in design.api_endpoints)
            post_exists = any(ep.method.upper() == "POST" and ep.path == f"/api/{entity}" for ep in design.api_endpoints)
            if not list_exists or not post_exists:
                msg = f"Entity '{entity}' missing CRUD endpoints (GET /api/{entity} and/or POST /api/{entity})"
                self._issue(msg, severity="warning", location=entity, suggestion="Add missing CRUD endpoints")
                # auto-fix: add missing endpoints
                table = self._ensure_table(design, entity)
                if not list_exists:
                    design.api_endpoints.append(APIEndpoint(method="GET", path=f"/api/{entity}", description=f"List {entity}", request_body=None, response_schema={"items": [f.name for f in table.fields]}))
                    self.auto_fixes.append(f"Auto-added GET /api/{entity}")
                if not post_exists:
                    design.api_endpoints.append(APIEndpoint(method="POST", path=f"/api/{entity}", description=f"Create {entity}", request_body={"type": "object"}, response_schema={"id": "uuid"}))
                    self.auto_fixes.append(f"Auto-added POST /api/{entity}")

    def rule_broken_relationships(self, intent: IntentOutput, design: SystemDesignOutput) -> None:
        """7. Broken relationships between entities

        Why: Foreign-key-like fields (ending with '_id') should point to existing tables.
        """
        relationship_lookup = self._relationship_lookup(design)
        for table in design.db_tables:
            for field in table.fields:
                if field.name.endswith("_id"):
                    normalized_table = self._normalize_name(table.name)
                    normalized_field = self._normalize_name(field.name)
                    ref = relationship_lookup.get((normalized_table, normalized_field))
                    if not ref:
                        ref = self._infer_relationship_target(field.name, design)
                    if not ref:
                        continue
                    target_table = self._find_table(design, ref)
                    if not target_table:
                        msg = f"Field '{field.name}' in table '{table.name}' appears to reference missing table '{ref}'"
                        self._issue(msg, severity="error", location=table.name, suggestion=f"Add table '{ref}' or rename '{field.name}'")
                        self._ensure_table(design, ref)

    def rule_empty_or_incomplete_schemas(self, intent: IntentOutput, design: SystemDesignOutput) -> None:
        """8. Empty or incomplete schemas

        Why: Empty DB tables or endpoints with empty response/request schemas are unusable.
        """
        for table in design.db_tables:
            if not table.fields or len(table.fields) == 0:
                msg = f"DB table '{table.name}' has no fields"
                self._issue(msg, severity="error", location=table.name, suggestion="Add at least an 'id' and a few fields")
                # auto-fix
                self._ensure_table(design, table.name)

        for ep in design.api_endpoints:
            if not ep.response_schema:
                msg = f"API endpoint {ep.method} {ep.path} has empty response_schema"
                self._issue(msg, severity="warning", location=ep.path, suggestion="Populate response_schema to match DB table fields")
                # safe auto-fix: try to map to table
                parts = ep.path.strip("/").split("/")
                if len(parts) >= 2 and parts[0] == "api":
                    table = self._find_table(design, parts[1])
                    if table:
                        ep.response_schema = {"items": [f.name for f in table.fields]}
                        self.auto_fixes.append(f"Auto-populated response_schema for {ep.method} {ep.path}")

    # --- Runner -----------------------------------------------------------------
    def run(self, intent: IntentOutput, design: SystemDesignOutput) -> ValidationResult:
        """Execute all validation rules and return a ValidationResult.

        The validator mutates `design` in-place for safe auto-fixes. The
        returned `ValidationResult` contains the audit trail.
        """
        # reset state
        self.issues = []
        self.warnings = []
        self.auto_fixes = []

        # run rules in a logical order
        rules = [
            self.rule_missing_tables_for_endpoints,
            self.rule_missing_api_for_ui_actions,
            self.rule_auth_consistency,
            self.rule_duplicates,
            self.rule_invalid_field_references,
            self.rule_missing_crud,
            self.rule_broken_relationships,
            self.rule_empty_or_incomplete_schemas,
        ]

        for r in rules:
            try:
                r(intent, design)
            except Exception as e:
                # any unexpected error in a rule should be captured as an issue
                logger.exception("Validation rule failed: %s", r.__name__)
                self._issue(f"Internal validator error in {r.__name__}: {e}", severity="error")

        errors = len(self.issues)
        warns = len(self.warnings)
        score, breakdown = self._compute_consistency_score_with_breakdown(intent, design)

        result = ValidationResult(
            validation_passed=(errors == 0),
            issues=self.issues,
            warnings=self.warnings,
            auto_fixes=self.auto_fixes,
            consistency_score=score,
            score_breakdown=breakdown,
            issues_found=errors,
            warnings_found=warns,
            auto_fixes_applied=len(self.auto_fixes),
        )

        logger.info(
            "Validation completed: %d errors, %d warnings, %d fixes applied, score=%.1f",
            errors, warns, len(self.auto_fixes), score,
        )
        return result

    def _compute_schema_completeness(self, design: SystemDesignOutput) -> float:
        if not design.db_tables:
            return 0.0
        table_scores: List[float] = []
        for table in design.db_tables:
            fields = table.fields or []
            field_names = {self._normalize_name(field.name) for field in fields}
            score = 0.0
            if any(name == "id" for name in field_names):
                score += 0.3
            if len(fields) >= 4:
                score += 0.3
            if any(name not in {"id", "created_at", "updated_at"} for name in field_names):
                score += 0.2
            if any(name.endswith("_id") for name in field_names):
                score += 0.2
            table_scores.append(min(1.0, score))
        return round(sum(table_scores) / len(table_scores), 2)

    def _compute_relationship_validity(self, design: SystemDesignOutput) -> float:
        fk_fields: List[tuple] = []
        relationship_lookup = self._relationship_lookup(design)
        for table in design.db_tables:
            for field in table.fields:
                if field.name.endswith("_id"):
                    fk_fields.append((self._normalize_name(table.name), self._normalize_name(field.name), field.name))

        if not fk_fields:
            return 1.0

        valid = 0
        for table_name, field_name, raw_field in fk_fields:
            target = relationship_lookup.get((table_name, field_name)) or self._infer_relationship_target(raw_field, design)
            if target and self._find_table(design, target):
                valid += 1
        return round(valid / len(fk_fields), 2)

    def _compute_api_coverage(self, design: SystemDesignOutput) -> float:
        if not design.db_tables:
            return 0.0
        total = len(design.db_tables)
        covered = 0
        for table in design.db_tables:
            collection = self._normalize_name(table.name)
            required_paths = {
                ("GET", self._normalize_name(f"/api/{collection}")),
                ("POST", self._normalize_name(f"/api/{collection}")),
                ("GET", self._normalize_name(f"/api/{collection}/{{id}}")),
            }
            existing = {(ep.method.upper(), self._normalize_name(ep.path)) for ep in design.api_endpoints if self._normalize_name(ep.path).startswith(f"api_{collection}")}
            if required_paths.issubset(existing):
                covered += 1
        return round(covered / total, 2)

    def _compute_auth_consistency(self, intent: IntentOutput, design: SystemDesignOutput) -> float:
        if intent.auth_required:
            has_users = any(self._normalize_name(table.name) in {"users", "accounts"} for table in design.db_tables)
            strategy_ok = bool(design.auth_strategy and design.auth_strategy.lower() != "none")
            return 1.0 if has_users and strategy_ok else 0.0
        return 1.0 if not design.auth_strategy or design.auth_strategy.lower() == "none" else 0.8

    def _compute_issue_factor(self) -> float:
        errors = len(self.issues)
        warnings = len(self.warnings)
        score = 1.0 - (errors * 0.10 + warnings * 0.03)
        return round(max(0.0, score), 2)

    def _compute_consistency_score(self, intent: IntentOutput, design: SystemDesignOutput) -> float:
        """Retained for backward-compatibility; delegates to the breakdown version."""
        score, _ = self._compute_consistency_score_with_breakdown(intent, design)
        return score

    def _compute_consistency_score_with_breakdown(
        self, intent: IntentOutput, design: SystemDesignOutput
    ) -> tuple:
        """Return (overall_score, ScoreBreakdown) with all five sub-scores."""
        schema_raw = self._compute_schema_completeness(design)
        rel_raw = self._compute_relationship_validity(design)
        api_raw = self._compute_api_coverage(design)
        auth_raw = self._compute_auth_consistency(intent, design)
        issue_raw = self._compute_issue_factor()

        # Scale each raw [0-1] value to [0-100]
        breakdown = ScoreBreakdown(
            schema_completeness=round(schema_raw * 100, 1),
            relationship_integrity=round(rel_raw * 100, 1),
            api_coverage=round(api_raw * 100, 1),
            auth_consistency=round(auth_raw * 100, 1),
            validation_quality=round(issue_raw * 100, 1),
        )

        overall = round(
            schema_raw * 0.25
            + rel_raw * 0.30
            + api_raw * 0.20
            + auth_raw * 0.15
            + issue_raw * 0.10,
            4,
        ) * 100
        return round(overall, 2), breakdown


def check_consistency(intent: IntentOutput, design: SystemDesignOutput, apply_fixes: bool = False) -> ValidationResult:
    """Compatibility wrapper used by existing pipeline.

    When `apply_fixes` is False, the validator runs on a deep copy so the
    caller's `design` object is not mutated.
    """
    validator = Validator()
    working_design = design if apply_fixes else deepcopy(design)
    return validator.run(intent, working_design)

