from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class LLMClientBase(ABC):
    """Abstract base class for LLM adapter implementations.

    Implementations must provide methods to generate JSON or text outputs and
    validate responses according to a schema.
    """

    @abstractmethod
    def generate_text(self, prompt: str, timeout: Optional[float] = None, **kwargs) -> str:
        """Generate free-form text from the LLM.

        Raises an exception on permanent failure.
        """

    @abstractmethod
    def generate_json(self, prompt: str, timeout: Optional[float] = None, **kwargs) -> Dict[str, Any]:
        """Generate JSON output. The implementation should parse and return a Python dict.

        Implementations should attempt to validate and parse the LLM response. Raise ValueError
        when parsing fails.
        """

    @abstractmethod
    def validate_response(self, response: Any, schema: Optional[Dict[str, Any]] = None) -> bool:
        """Validate a response against an optional schema. Returns True if valid."""
