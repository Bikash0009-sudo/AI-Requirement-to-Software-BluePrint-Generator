from __future__ import annotations
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Literal


# ---------------------------------------------------------------------------
# Stage 1 output
# ---------------------------------------------------------------------------
class IntentOutput(BaseModel):
    app_name: str
    app_type: str  # "task_manager" | "ecommerce" | "social" | "blog" | "other"
    core_features: List[str]
    target_users: str
    auth_required: bool
    data_entities: List[str]
    user_roles: List[str] = Field(default_factory=list)

    # New fields (backward-compatible — all have defaults)
    non_functional_requirements: Dict[str, List[str]] = Field(default_factory=dict)
    architecture_recommendations: Dict[str, str] = Field(default_factory=dict)
    deployment_recommendations: Dict[str, str] = Field(default_factory=dict)


# ---------------------------------------------------------------------------
# Stage 2/3 output — system design
# ---------------------------------------------------------------------------
class UIComponent(BaseModel):
    name: str
    type: str  # "page" | "form" | "list" | "card" | "modal"
    fields: List[str]
    actions: List[str]


class APIEndpoint(BaseModel):
    method: str  # "GET" | "POST" | "PUT" | "DELETE" | "PATCH"
    path: str
    description: str
    request_body: Optional[Dict[str, Any]] = None
    response_schema: Dict[str, Any]


class DBField(BaseModel):
    name: str
    type: str  # "string" | "integer" | "boolean" | "timestamp" | "uuid"
    required: bool
    unique: bool = False


class DBTable(BaseModel):
    name: str
    fields: List[DBField]


class Relationship(BaseModel):
    source_table: str
    source_field: str
    target_table: str
    relation_type: str  # "one_to_many" | "many_to_many" | "one_to_one"


class AccessRule(BaseModel):
    role: str
    resource: str
    actions: List[str]


class WorkflowStep(BaseModel):
    step: int
    name: str
    description: str
    actor: str  # which role performs this step


class DomainWorkflow(BaseModel):
    name: str
    description: str
    steps: List[WorkflowStep]


class SystemDesignOutput(BaseModel):
    ui_components: List[UIComponent]
    api_endpoints: List[APIEndpoint]
    db_tables: List[DBTable]
    relationships: List[Relationship] = Field(default_factory=list)
    access_rules: List[AccessRule] = Field(default_factory=list)
    auth_strategy: str  # "jwt" | "session" | "oauth" | "none"

    # New fields (backward-compatible)
    workflows: List[DomainWorkflow] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Stage 4 output
# ---------------------------------------------------------------------------
class ValidationIssue(BaseModel):
    id: str
    message: str
    severity: Literal["error", "warning", "info"]
    location: Optional[str] = None
    suggestion: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class ScoreBreakdown(BaseModel):
    schema_completeness: float = 0.0
    relationship_integrity: float = 0.0
    api_coverage: float = 0.0
    auth_consistency: float = 0.0
    validation_quality: float = 0.0


class ValidationResult(BaseModel):
    validation_passed: bool
    issues: List[ValidationIssue]
    warnings: List[ValidationIssue]
    auto_fixes: List[str]
    consistency_score: float

    # New fields (backward-compatible)
    score_breakdown: ScoreBreakdown = Field(default_factory=ScoreBreakdown)
    issues_found: int = 0
    warnings_found: int = 0
    auto_fixes_applied: int = 0


# ---------------------------------------------------------------------------
# Final assembled output
# ---------------------------------------------------------------------------
class FinalAppConfig(BaseModel):
    spec_id: str
    intent: IntentOutput
    design: SystemDesignOutput
    validation: ValidationResult
    generated_at: str
