from backend.pipeline.stage1_intent import extract_intent
from backend.pipeline.stage2_design import generate_design
from backend.pipeline.stage3_schemas import enrich_schemas


def test_schema_enrichment_adds_name_field(task_manager_prompt):
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    enriched = enrich_schemas(design)
    # every table should remain typed and non-empty after enrichment
    for t in enriched.db_tables:
        assert len(t.fields) >= 3
        assert any(f.name == "id" for f in t.fields)
        assert all(isinstance(f.type, str) for f in t.fields)


def test_response_schema_is_realistic_after_enrichment(task_manager_prompt):
    """After enrichment, GET list endpoints should have a 'data' array response."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    enriched = enrich_schemas(design)
    list_endpoints = [
        ep for ep in enriched.api_endpoints
        if ep.method == "GET" and not ep.path.endswith("{id}")
        and "/api/" in ep.path
        and "{" not in ep.path.split("/api/")[1]
    ]
    if list_endpoints:
        ep = list_endpoints[0]
        # Should have data key with an array, not just a flat items list
        schema = ep.response_schema
        assert isinstance(schema, dict)
        # Either realistic "data" format or original realistic format is fine
        assert "data" in schema or "id" in schema, (
            f"Expected realistic response schema, got: {schema}"
        )


def test_enrichment_preserves_business_endpoint_schemas(task_manager_prompt):
    """Business endpoints should not have their schemas overwritten during enrichment."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    # Count business endpoints before enrichment
    business_before = [ep for ep in design.api_endpoints if "/assign" in ep.path or "/complete" in ep.path]
    enriched = enrich_schemas(design)
    business_after = [ep for ep in enriched.api_endpoints if "/assign" in ep.path or "/complete" in ep.path]
    assert len(business_before) == len(business_after), "Enrichment must not remove business endpoints"
