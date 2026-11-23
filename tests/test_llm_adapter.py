from backend.llm.base import LLMClientBase
from backend.pipeline.stage1_intent import extract_intent
from backend.pipeline.stage2_design import generate_design
from backend.pipeline.stage3_schemas import enrich_schemas
from backend.models.schemas import IntentOutput, SystemDesignOutput


class MockLLM(LLMClientBase):
    def __init__(self, resp_json=None):
        self.resp_json = resp_json or {}

    def generate_text(self, prompt: str, timeout: float = None, **kwargs) -> str:
        return str(self.resp_json)

    def generate_json(self, prompt: str, timeout: float = None, **kwargs):
        return self.resp_json

    def validate_response(self, response, schema: dict = None) -> bool:
        return True


def test_stage1_uses_llm_for_intent():
    mock_out = {
        "app_name": "MyApp",
        "app_type": "task_manager",
        "core_features": ["tasks"],
        "target_users": "teams",
        "auth_required": True,
        "data_entities": ["User", "Task"]
    }
    client = MockLLM(resp_json=mock_out)
    intent = extract_intent("ignored because llm used", llm_client=client)
    assert isinstance(intent, IntentOutput)
    assert intent.app_name == "MyApp"
    assert intent.auth_required is True


def test_stage2_uses_llm_for_design():
    mock_design = {
        "ui_components": [],
        "api_endpoints": [],
        "db_tables": [],
        "auth_strategy": "jwt"
    }
    client = MockLLM(resp_json=mock_design)
    # create a minimal IntentOutput to pass
    intent = IntentOutput(app_name="X", app_type="other", core_features=["a"], target_users="u", auth_required=False, data_entities=[])
    design = generate_design(intent, llm_client=client)
    assert isinstance(design, SystemDesignOutput)
    assert design.auth_strategy == "jwt"


def test_stage3_uses_llm_for_enrichment():
    mock_design = {
        "ui_components": [],
        "api_endpoints": [],
        "db_tables": [],
        "auth_strategy": "none"
    }
    client = MockLLM(resp_json=mock_design)
    design = enrich_schemas(SystemDesignOutput(ui_components=[], api_endpoints=[], db_tables=[], auth_strategy="none"), llm_client=client)
    assert isinstance(design, SystemDesignOutput)
