"""Tests for the export functionality added in AI Requirement-to-Software BluePrint Generator v2.

Covers:
- JSON export data integrity
- Markdown export formatting
- The _spec_to_markdown helper function in main.py
"""
import pytest

from backend.pipeline.stage1_intent import extract_intent
from backend.pipeline.stage2_design import generate_design
from backend.pipeline.stage3_schemas import enrich_schemas
from backend.pipeline.stage4_validator import check_consistency
from backend.pipeline.stage5_assembly import assemble_final
from backend.main import _spec_to_markdown


def _build_spec(prompt: str) -> dict:
    """Helper: run full pipeline and return spec dict."""
    intent = extract_intent(prompt)
    design = generate_design(intent)
    design = enrich_schemas(design)
    validation = check_consistency(intent, design, apply_fixes=True)
    final = assemble_final(intent, design, validation)
    return final.model_dump()


@pytest.fixture
def task_manager_spec():
    return _build_spec(
        "Build a task management app for teams with roles, projects, tasks, comments, deadlines, and notifications."
    )


@pytest.fixture
def ecommerce_spec():
    return _build_spec(
        "Create an online store for handmade goods with product listings, cart, checkout, and Stripe payments."
    )


# ---------------------------------------------------------------------------
# JSON export integrity tests
# ---------------------------------------------------------------------------

def test_spec_dict_has_required_top_level_keys(task_manager_spec):
    """The serialised spec must have all required top-level keys."""
    required = {"spec_id", "intent", "design", "validation", "generated_at"}
    assert required.issubset(task_manager_spec.keys())


def test_spec_id_is_hex_string(task_manager_spec):
    spec_id = task_manager_spec["spec_id"]
    assert isinstance(spec_id, str)
    assert len(spec_id) == 32  # uuid4().hex is 32 hex chars
    int(spec_id, 16)  # Must be valid hex


def test_spec_intent_has_nfrs(task_manager_spec):
    nfrs = task_manager_spec["intent"]["non_functional_requirements"]
    assert isinstance(nfrs, dict)
    assert "security" in nfrs
    assert len(nfrs["security"]) > 0


def test_spec_intent_has_arch_recommendations(task_manager_spec):
    arch = task_manager_spec["intent"]["architecture_recommendations"]
    assert isinstance(arch, dict)
    assert "database" in arch


def test_spec_intent_has_deployment_recommendations(task_manager_spec):
    deploy = task_manager_spec["intent"]["deployment_recommendations"]
    assert isinstance(deploy, dict)
    assert "frontend" in deploy


def test_spec_has_workflows(task_manager_spec):
    workflows = task_manager_spec["design"]["workflows"]
    assert isinstance(workflows, list)
    assert len(workflows) >= 1
    wf = workflows[0]
    assert "name" in wf
    assert "steps" in wf
    assert len(wf["steps"]) >= 1


def test_spec_has_score_breakdown(task_manager_spec):
    breakdown = task_manager_spec["validation"]["score_breakdown"]
    assert isinstance(breakdown, dict)
    for key in ["schema_completeness", "relationship_integrity", "api_coverage", "auth_consistency", "validation_quality"]:
        assert key in breakdown
        assert 0 <= breakdown[key] <= 100


def test_spec_has_summary_counts(task_manager_spec):
    v = task_manager_spec["validation"]
    assert "issues_found" in v
    assert "warnings_found" in v
    assert "auto_fixes_applied" in v
    assert isinstance(v["issues_found"], int)
    assert isinstance(v["warnings_found"], int)
    assert isinstance(v["auto_fixes_applied"], int)


# ---------------------------------------------------------------------------
# Markdown export tests
# ---------------------------------------------------------------------------

def test_markdown_output_is_string(task_manager_spec):
    md = _spec_to_markdown(task_manager_spec)
    assert isinstance(md, str)
    assert len(md) > 100


def test_markdown_contains_app_name(task_manager_spec):
    md = _spec_to_markdown(task_manager_spec)
    app_name = task_manager_spec["intent"]["app_name"]
    assert app_name in md


def test_markdown_contains_spec_id(task_manager_spec):
    md = _spec_to_markdown(task_manager_spec)
    spec_id = task_manager_spec["spec_id"]
    assert spec_id in md


def test_markdown_has_database_section(task_manager_spec):
    md = _spec_to_markdown(task_manager_spec)
    assert "## Database Schema" in md


def test_markdown_has_api_endpoints_section(task_manager_spec):
    md = _spec_to_markdown(task_manager_spec)
    assert "## API Endpoints" in md


def test_markdown_has_validation_section(task_manager_spec):
    md = _spec_to_markdown(task_manager_spec)
    assert "## Validation Report" in md
    assert "Consistency Score" in md


def test_markdown_has_nfr_section(task_manager_spec):
    md = _spec_to_markdown(task_manager_spec)
    assert "Non-Functional Requirements" in md


def test_markdown_has_architecture_section(task_manager_spec):
    md = _spec_to_markdown(task_manager_spec)
    assert "Architecture Recommendations" in md


def test_markdown_has_deployment_section(task_manager_spec):
    md = _spec_to_markdown(task_manager_spec)
    assert "Deployment Recommendations" in md


def test_markdown_has_workflows_section(task_manager_spec):
    md = _spec_to_markdown(task_manager_spec)
    assert "Workflows" in md


def test_markdown_has_access_rules_section(task_manager_spec):
    md = _spec_to_markdown(task_manager_spec)
    assert "Access Control Rules" in md


def test_markdown_ecommerce_contains_checkout(ecommerce_spec):
    """E-commerce Markdown must reference checkout API."""
    md = _spec_to_markdown(ecommerce_spec)
    assert "checkout" in md.lower() or "orders" in md.lower()


def test_markdown_score_breakdown_table(task_manager_spec):
    """Score breakdown values should appear as a table in the Markdown."""
    md = _spec_to_markdown(task_manager_spec)
    assert "Schema Completeness" in md
    assert "Relationship Integrity" in md
    assert "Api Coverage" in md
