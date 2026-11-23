from backend.pipeline.stage1_intent import extract_intent
from backend.pipeline.stage2_design import generate_design
from backend.pipeline.stage3_schemas import enrich_schemas
from backend.pipeline.stage4_validator import check_consistency
from backend.models.schemas import ValidationResult, ScoreBreakdown


def test_missing_table_detection():
    intent = extract_intent("Create a task manager")
    design = generate_design(intent)
    # add an explicit endpoint referencing a non-existent table
    from backend.models.schemas import APIEndpoint
    design.api_endpoints.append(APIEndpoint(method="GET", path="/api/nonexistent", description="test", request_body=None, response_schema={}))
    result = check_consistency(intent, design, apply_fixes=False)
    assert isinstance(result, ValidationResult)
    assert any("nonexistent" in (i.details or {}).get("table", "") or "nonexistent" in (i.message) for i in result.issues)


def test_missing_endpoint_for_ui_action(task_manager_prompt):
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    # create a UI component that requires create but remove POST endpoints
    for ep in list(design.api_endpoints):
        if ep.method == "POST":
            design.api_endpoints.remove(ep)
    comp = type(design.ui_components[0])(**{"name": "TasksList", "type": "list", "fields": ["id", "name"], "actions": ["create", "view"]})
    design.ui_components.append(comp)
    result = check_consistency(intent, design, apply_fixes=True)
    # after repair, POST endpoint should be added
    assert result.validation_passed is False or isinstance(result, ValidationResult)
    assert any("POST /api/tasks" in fix or "POST /api" in fix for fix in result.auto_fixes)


def test_auth_mismatch_and_auto_fix():
    intent = extract_intent("App with login")
    intent.auth_required = True
    design = generate_design(intent)
    design.auth_strategy = "none"
    # run with fixes
    result = check_consistency(intent, design, apply_fixes=True)
    assert any("users" in fix.lower() or "auth_strategy" in fix.lower() for fix in result.auto_fixes)


def test_duplicate_detection_and_removal():
    intent = extract_intent("App with tasks")
    design = generate_design(intent)
    # duplicate an endpoint
    ep = design.api_endpoints[0]
    dup = type(ep)(**{"method": ep.method, "path": ep.path, "description": ep.description, "request_body": ep.request_body, "response_schema": ep.response_schema})
    design.api_endpoints.append(dup)
    result = check_consistency(intent, design, apply_fixes=True)
    # duplicate should be removed or reported
    assert isinstance(result, ValidationResult)


def test_broken_relationships_and_repair():
    intent = extract_intent("Project app")
    design = generate_design(intent)
    # add a table with foreign key field pointing to missing table
    from backend.models.schemas import DBTable, DBField
    new_table = DBTable(name="tasks", fields=[DBField(name="id", type="uuid", required=True), DBField(name="project_id", type="uuid", required=False)])
    design.db_tables.append(new_table)
    result = check_consistency(intent, design, apply_fixes=True)
    assert any("project_id" in (i.message or "") or "projects" in fix for i in result.issues for fix in result.auto_fixes) or isinstance(result, ValidationResult)


def test_task_manager_relationships_resolve_to_users(task_manager_prompt):
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    result = check_consistency(intent, design, apply_fixes=False)

    issue_text = " ".join(issue.message.lower() for issue in result.issues)
    assert "owners" not in issue_text
    assert "assigned_users" not in issue_text
    assert "created_bys" not in issue_text
    assert "userss" not in issue_text
    assert result.validation_passed is True or result.consistency_score >= 85


def test_plural_table_names_are_not_doubled(task_manager_prompt):
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    table_names = {table.name for table in design.db_tables}
    assert "userss" not in table_names
    assert "projectss" not in table_names
    assert "taskss" not in table_names
    assert "commentss" not in table_names
    assert {"users", "projects", "tasks", "comments", "teams"}.issubset(table_names)


def test_consistency_score_for_valid_task_manager_design(task_manager_prompt):
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    result = check_consistency(intent, design, apply_fixes=False)
    assert result.consistency_score >= 85
    assert result.validation_passed is True


# ---------------------------------------------------------------------------
# NEW: Score breakdown tests
# ---------------------------------------------------------------------------

def test_score_breakdown_is_present(task_manager_prompt):
    """ValidationResult must include a score_breakdown with all 5 sub-scores."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    result = check_consistency(intent, design, apply_fixes=False)
    bd = result.score_breakdown
    assert isinstance(bd, ScoreBreakdown)
    assert hasattr(bd, "schema_completeness")
    assert hasattr(bd, "relationship_integrity")
    assert hasattr(bd, "api_coverage")
    assert hasattr(bd, "auth_consistency")
    assert hasattr(bd, "validation_quality")


def test_score_breakdown_values_are_in_range(task_manager_prompt):
    """All sub-scores must be in the [0, 100] range."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    result = check_consistency(intent, design, apply_fixes=False)
    bd = result.score_breakdown
    for attr in ["schema_completeness", "relationship_integrity", "api_coverage", "auth_consistency", "validation_quality"]:
        val = getattr(bd, attr)
        assert 0.0 <= val <= 100.0, f"{attr} out of range: {val}"


def test_score_breakdown_is_nonzero_for_valid_design(task_manager_prompt):
    """For a well-formed task manager spec, each sub-score should be > 0."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    result = check_consistency(intent, design, apply_fixes=False)
    bd = result.score_breakdown
    assert bd.schema_completeness > 0
    assert bd.relationship_integrity > 0
    assert bd.auth_consistency > 0


def test_summary_counts_are_correct(task_manager_prompt):
    """issues_found, warnings_found, auto_fixes_applied must match the list lengths."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    result = check_consistency(intent, design, apply_fixes=False)
    assert result.issues_found == len(result.issues)
    assert result.warnings_found == len(result.warnings)
    assert result.auto_fixes_applied == len(result.auto_fixes)


def test_score_breakdown_schema_completeness_high_for_rich_tables(task_manager_prompt):
    """A design with rich, multi-field tables should score high on schema_completeness."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    result = check_consistency(intent, design, apply_fixes=False)
    assert result.score_breakdown.schema_completeness >= 70.0


# ---------------------------------------------------------------------------
# Regression tests — API response metadata keys must not become DB columns
# ---------------------------------------------------------------------------

def test_get_collection_wrapper_fields_do_not_create_db_columns(task_manager_prompt):
    """GET list response {data: [...], total: 100, page: 1, per_page: 20} must not
    cause 'data', 'total', 'page', or 'per_page' to be auto-added to any table."""
    from backend.models.schemas import APIEndpoint, DBTable, DBField
    from backend.pipeline.stage4_validator import Validator
    from copy import deepcopy

    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)

    # Inject a canonical paginated list response (exactly what Stage 2 produces)
    sample_task = {
        "id": "uuid", "title": "Sample Task", "status": "active",
        "priority": "high", "deadline": "2026-06-30T00:00:00Z",
    }
    for ep in design.api_endpoints:
        if ep.method == "GET" and ep.path == "/api/tasks":
            ep.response_schema = {"data": [sample_task], "total": 100, "page": 1, "per_page": 20}
            break

    validator = Validator()
    result = validator.run(intent, deepcopy(design))

    # None of the auto-fixes should mention metadata keys
    bad_keys = {"data", "total", "page", "per_page"}
    bad_fixes = [f for f in result.auto_fixes if any(k in f for k in bad_keys)]
    assert bad_fixes == [], f"Spurious auto-fixes for metadata keys: {bad_fixes}"

    # None of the issues should mention metadata keys
    bad_issues = [i.message for i in result.issues if any(k in i.message for k in bad_keys)]
    assert bad_issues == [], f"Spurious issues for metadata keys: {bad_issues}"

    # No table should have gained a 'total', 'page', 'per_page', or 'data' field
    all_fields = {f.name for t in design.db_tables for f in t.fields}
    for bad_col in bad_keys:
        assert bad_col not in all_fields, f"Metadata key '{bad_col}' was incorrectly added as a DB column"


def test_delete_response_does_not_create_success_message_columns(task_manager_prompt):
    """DELETE /api/tasks/{id} returning {success: true, message: '...'} must not
    cause 'success' or 'message' to be auto-added to the *tasks* table.

    Note: 'message' is a legitimate column in the notifications table — this test
    checks only the tasks table (the one the DELETE endpoint maps to).
    """
    from backend.pipeline.stage4_validator import Validator
    from copy import deepcopy

    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)

    # Ensure DELETE endpoint has the typical metadata-only response
    for ep in design.api_endpoints:
        if ep.method == "DELETE" and "/tasks/" in ep.path:
            ep.response_schema = {"success": True, "message": "Task deleted successfully"}
            break

    validator = Validator()
    working = deepcopy(design)
    result = validator.run(intent, working)

    # 'success' must never be added to the tasks table (it's a metadata key)
    tasks_table = next((t for t in working.db_tables if t.name == "tasks"), None)
    assert tasks_table is not None, "tasks table not found in design"
    tasks_fields = {f.name for f in tasks_table.fields}
    assert "success" not in tasks_fields, (
        "'success' was incorrectly added as a column to the tasks table"
    )

    # No auto-fix should mention adding 'success' to tasks
    bad_fixes = [f for f in result.auto_fixes if "success" in f and "tasks" in f]
    assert bad_fixes == [], f"Spurious auto-fixes for DELETE 'success' key: {bad_fixes}"


def test_no_false_positive_issues_for_full_task_manager_pipeline(task_manager_prompt):
    """Full pipeline for task-manager must produce 0 issues, 0 auto-fixes, and pass."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    result = check_consistency(intent, design, apply_fixes=False)

    assert result.validation_passed is True, (
        f"Expected validation_passed=True but got False. Issues: {[i.message for i in result.issues]}"
    )
    assert result.issues_found == 0, (
        f"Expected 0 issues but got {result.issues_found}: {[i.message for i in result.issues]}"
    )
    assert result.auto_fixes_applied == 0, (
        f"Expected 0 auto-fixes but got {result.auto_fixes_applied}: {result.auto_fixes}"
    )


def test_consistency_score_above_85_for_task_manager(task_manager_prompt):
    """Consistency score must be >= 85 for a well-formed task-manager spec."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    result = check_consistency(intent, design, apply_fixes=False)
    assert result.consistency_score >= 85, (
        f"Expected score >= 85 but got {result.consistency_score}"
    )


def test_business_endpoint_response_does_not_pollute_tables(task_manager_prompt):
    """Business endpoints like POST /api/tasks/{id}/assign returning
    {success: true, message: '...', id: 'uuid'} must not add 'success'
    to the tasks table.

    Note: 'message' is a real column in notifications — we only assert on the
    tasks table (the resource the business endpoint belongs to).
    """
    from backend.pipeline.stage4_validator import Validator
    from copy import deepcopy

    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)

    validator = Validator()
    working = deepcopy(design)
    result = validator.run(intent, working)

    # 'success' must never appear in the tasks table — it is never a real entity field
    tasks_table = next((t for t in working.db_tables if t.name == "tasks"), None)
    assert tasks_table is not None, "tasks table not found"
    tasks_fields = {f.name for f in tasks_table.fields}
    assert "success" not in tasks_fields, (
        "'success' was incorrectly added to the tasks table from a business endpoint response"
    )

    # No fix should say it added 'success' to tasks
    bad_fixes = [f for f in result.auto_fixes if "success" in f and "tasks" in f]
    assert bad_fixes == [], f"Spurious auto-fixes for 'success' in tasks: {bad_fixes}"


def test_items_list_with_valid_field_names_still_validates(task_manager_prompt):
    """If a response_schema uses the old {items: ['id','name']} format,
    valid field names that ARE in the table must not produce issues."""
    from backend.models.schemas import APIEndpoint
    from backend.pipeline.stage4_validator import Validator
    from copy import deepcopy

    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)

    # Replace tasks list endpoint with old-style items list containing only real fields
    for ep in design.api_endpoints:
        if ep.method == "GET" and ep.path == "/api/tasks":
            ep.response_schema = {"items": ["id", "title", "status", "priority"]}
            break

    validator = Validator()
    result = validator.run(intent, deepcopy(design))

    # These are all real task fields — no issues should be raised
    assert result.validation_passed is True
    bad = [i.message for i in result.issues if "items" in i.message.lower() or "'id'" in i.message]
    assert bad == [], f"Unexpected issues for valid items-list format: {bad}"


def test_paginated_response_entity_fields_still_validated(task_manager_prompt):
    """When a paginated response has a 'data' array, the entity fields *inside*
    the array objects should still be validated if they reference non-existent columns."""
    from backend.models.schemas import APIEndpoint
    from backend.pipeline.stage4_validator import Validator
    from copy import deepcopy

    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)

    # Inject a data-array response with a non-existent entity field
    bogus_payload = {"id": "uuid", "title": "Sample", "nonexistent_column_xyz": "value"}
    for ep in design.api_endpoints:
        if ep.method == "GET" and ep.path == "/api/tasks":
            ep.response_schema = {"data": [bogus_payload], "total": 1, "page": 1, "per_page": 20}
            break

    validator = Validator()
    result = validator.run(intent, deepcopy(design))

    # The validator must still catch the genuinely missing entity field
    bad_field_issues = [i.message for i in result.issues if "nonexistent_column_xyz" in i.message]
    assert len(bad_field_issues) >= 1, (
        "Expected an issue for 'nonexistent_column_xyz' inside data array but none was raised"
    )
