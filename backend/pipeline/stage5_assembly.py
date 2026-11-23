import uuid
from datetime import datetime, timezone

from backend.models.schemas import (
    FinalAppConfig,
    IntentOutput,
    SystemDesignOutput,
    ValidationResult,
)


def assemble_final(
    intent: IntentOutput,
    design: SystemDesignOutput,
    validation: ValidationResult,
) -> FinalAppConfig:
    """Assemble all pipeline stages into the final output.

    Uses timezone-aware UTC datetime (no deprecation warnings).
    Generates a unique spec_id for export and retrieval.
    """
    spec_id = uuid.uuid4().hex
    generated_at = datetime.now(timezone.utc).isoformat()

    return FinalAppConfig(
        spec_id=spec_id,
        intent=intent,
        design=design,
        validation=validation,
        generated_at=generated_at,
    )
