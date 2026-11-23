from backend.models.schemas import SystemDesignOutput, DBField, DBTable
from typing import Any, Dict, Optional


# Realistic sample values to use in enriched response schemas
_FIELD_EXAMPLES: Dict[str, Any] = {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "created_at": "2026-06-01T10:00:00Z",
    "updated_at": "2026-06-15T14:30:00Z",
    "status": "active",
    "name": "Sample Name",
    "email": "user@example.com",
    "full_name": "Jane Smith",
    "role": "Manager",
    "title": "Sample Title",
    "description": "A detailed description.",
    "priority": "medium",
    "deadline": "2026-06-30T00:00:00Z",
    "due_date": "2026-06-30T00:00:00Z",
    "is_read": False,
    "score": 88,
    "rating": 4,
    "quantity": 1,
    "price_cents": 1999,
    "amount_cents": 1999,
    "total_cents": 1999,
}


def _realistic_response(fields: list) -> Dict[str, Any]:
    """Build a realistic example response object for an endpoint."""
    result: Dict[str, Any] = {}
    for f in fields:
        if f.name in {"password_hash"}:
            continue
        if f.name in _FIELD_EXAMPLES:
            result[f.name] = _FIELD_EXAMPLES[f.name]
        elif f.type == "uuid":
            result[f.name] = "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
        elif f.type == "boolean":
            result[f.name] = True
        elif f.type == "integer":
            result[f.name] = 1
        elif f.type == "timestamp":
            result[f.name] = "2026-06-01T00:00:00Z"
        else:
            result[f.name] = f"sample_{f.name}"
    return result


def enrich_schemas(design: SystemDesignOutput, llm_client: Optional[object] = None) -> SystemDesignOutput:
    """Add default typed fields to DB tables and ensure API response schemas are realistic.

    Conservative enrichment so outputs remain deterministic and valid.
    """
    # If an LLM client is provided, ask it to enrich schemas first (best-effort)
    if llm_client is not None:
        try:
            prompt = f"Enrich the following system design with concrete field types and response schemas: {design.model_dump_json() if hasattr(design, 'model_dump_json') else design.__dict__}"
            parsed = llm_client.generate_json(prompt, timeout=60)
            return SystemDesignOutput(**parsed)
        except Exception:
            # fall back to deterministic enrichment
            pass

    for table in design.db_tables:
        # If table has only id and created_at, add a name field
        if len(table.fields) <= 2:
            table.fields.append(DBField(name="name", type="string", required=False))
        # Ensure types are valid strings
        for f in table.fields:
            if not isinstance(f.type, str):
                f.type = "string"

    # Ensure API response_schema is a realistic example object where possible
    for endpoint in design.api_endpoints:
        parts = endpoint.path.strip("/").split("/")
        if len(parts) >= 2 and parts[0] == "api":
            table_name = parts[1]
            # Skip business API paths that have path params (e.g. {id})
            if "{" in table_name:
                continue
            match = next((t for t in design.db_tables if t.name == table_name), None)
            if match:
                safe_fields = [f for f in match.fields if f.name not in {"password_hash"}]
                realistic = _realistic_response(safe_fields)
                if endpoint.method == "GET" and not endpoint.path.endswith("{id}"):
                    # List endpoint — wrap in data array
                    if "data" not in endpoint.response_schema or isinstance(endpoint.response_schema.get("data"), list):
                        endpoint.response_schema = {
                            "data": [realistic],
                            "total": 42,
                            "page": 1,
                            "per_page": 20,
                        }
                elif endpoint.method in {"GET", "POST", "PUT"}:
                    endpoint.response_schema = realistic

    return design
