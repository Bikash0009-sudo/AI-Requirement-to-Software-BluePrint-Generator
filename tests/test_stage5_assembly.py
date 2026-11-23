import warnings

from backend.pipeline.stage1_intent import extract_intent
from backend.pipeline.stage2_design import generate_design
from backend.pipeline.stage3_schemas import enrich_schemas
from backend.pipeline.stage4_validator import check_consistency
from backend.pipeline.stage5_assembly import assemble_final


def test_final_appconfig_assembly(task_manager_prompt):
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    design = enrich_schemas(design)
    validation = check_consistency(intent, design, apply_fixes=True)
    final = assemble_final(intent, design, validation)
    assert final.intent.app_name
    assert final.design
    assert final.validation is not None


def test_validation_integration_e2e(ecommerce_prompt):
    intent = extract_intent(ecommerce_prompt)
    design = generate_design(intent)
    design = enrich_schemas(design)
    validation_before = check_consistency(intent, design, apply_fixes=False)
    validation_after = check_consistency(intent, design, apply_fixes=True)
    # repairs should not decrease the score
    assert validation_after.consistency_score >= validation_before.consistency_score


# ---------------------------------------------------------------------------
# NEW: spec_id and UTC timestamp tests
# ---------------------------------------------------------------------------

def test_spec_id_is_generated(task_manager_prompt):
    """Final output must include a non-empty spec_id."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    design = enrich_schemas(design)
    validation = check_consistency(intent, design, apply_fixes=True)
    final = assemble_final(intent, design, validation)
    assert hasattr(final, "spec_id")
    assert isinstance(final.spec_id, str)
    assert len(final.spec_id) > 0


def test_spec_id_is_unique():
    """Two consecutive assemblies must produce different spec_ids."""
    prompt = "Build a task manager for teams."
    intent1 = extract_intent(prompt)
    d1 = generate_design(intent1)
    v1 = check_consistency(intent1, d1)
    f1 = assemble_final(intent1, d1, v1)

    intent2 = extract_intent(prompt)
    d2 = generate_design(intent2)
    v2 = check_consistency(intent2, d2)
    f2 = assemble_final(intent2, d2, v2)

    assert f1.spec_id != f2.spec_id


def test_generated_at_is_iso_format(task_manager_prompt):
    """generated_at must be a valid ISO 8601 timestamp string."""
    from datetime import datetime
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    validation = check_consistency(intent, design)
    final = assemble_final(intent, design, validation)

    ts = final.generated_at
    assert isinstance(ts, str)
    assert len(ts) > 0
    # Should be parseable as an ISO datetime
    try:
        datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        raise AssertionError(f"generated_at is not a valid ISO timestamp: {ts}")


def test_no_utcnow_deprecation_warning(task_manager_prompt):
    """assemble_final must not trigger DeprecationWarning about datetime.utcnow()."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    validation = check_consistency(intent, design)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        final = assemble_final(intent, design, validation)

    utcnow_warnings = [
        w for w in caught
        if "utcnow" in str(w.message).lower() or "timezone" in str(w.category).lower()
    ]
    assert len(utcnow_warnings) == 0, f"Unexpected UTC warnings: {utcnow_warnings}"
    assert final is not None


def test_workflows_in_final_output(task_manager_prompt):
    """Final output must include domain workflows from Stage 2."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    design = enrich_schemas(design)
    validation = check_consistency(intent, design, apply_fixes=True)
    final = assemble_final(intent, design, validation)
    assert hasattr(final.design, "workflows")
    assert len(final.design.workflows) >= 1


def test_score_breakdown_in_final_output(task_manager_prompt):
    """Final validation result must include score_breakdown."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    validation = check_consistency(intent, design, apply_fixes=False)
    final = assemble_final(intent, design, validation)
    bd = final.validation.score_breakdown
    assert bd.schema_completeness >= 0
    assert bd.auth_consistency >= 0
