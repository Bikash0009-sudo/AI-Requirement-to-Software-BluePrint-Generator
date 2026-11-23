from __future__ import annotations
import json
import logging
import os
import time
from typing import Any, Dict, Optional

from .base import LLMClientBase

try:
    import anthropic
except Exception:
    anthropic = None

logger = logging.getLogger(__name__)


class AnthropicLLMClient(LLMClientBase):
    """Adapter for Anthropic's Claude API.

    This implementation wraps the official `anthropic` client when available.
    It adds retry and exponential backoff behavior and attempts simple JSON parsing.
    """

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None, max_retries: int = 3, request_timeout: float = 30.0):
        from dotenv import load_dotenv

        load_dotenv()
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.model = model or os.getenv("MODEL") or "claude-opus-4-5"
        self.max_retries = int(os.getenv("MAX_RETRIES", str(max_retries)))
        self.request_timeout = float(os.getenv("REQUEST_TIMEOUT", str(request_timeout)))

        if anthropic is None:
            logger.warning("`anthropic` package not available; AnthropicLLMClient will raise on calls unless mocked.")
            self.client = None
        else:
            # create the real client
            self.client = anthropic.Client(api_key=self.api_key)

    def _call_with_retry(self, func, *args, **kwargs):
        attempt = 0
        base = 0.5
        while True:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                attempt += 1
                if attempt > self.max_retries:
                    logger.exception("LLM call failed after %d attempts", attempt)
                    raise
                # exponential backoff with jitter
                sleep_for = base * (2 ** (attempt - 1))
                sleep_for = sleep_for * (0.8 + 0.4 * (time.time() % 1))
                logger.warning("LLM call failed (attempt %d/%d): %s — retrying in %.2fs", attempt, self.max_retries, e, sleep_for)
                time.sleep(sleep_for)

    def generate_text(self, prompt: str, timeout: Optional[float] = None, **kwargs) -> str:
        if self.client is None:
            raise RuntimeError("Anthropic client unavailable")

        timeout = timeout or self.request_timeout

        def _call():
            # Note: using messages API when available, mirror earlier usage patterns
            resp = self.client.completions.create(model=self.model, prompt=prompt, max_tokens=1000)
            # response content may vary depending on sdk version
            if hasattr(resp, "completion"):
                return resp.completion
            if hasattr(resp, "text"):
                return resp.text
            return str(resp)

        return self._call_with_retry(_call)

    def generate_json(self, prompt: str, timeout: Optional[float] = None, **kwargs) -> Dict[str, Any]:
        text = self.generate_text(prompt, timeout=timeout, **kwargs)
        # attempt to find first JSON object in text
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # try to sanitize: find first { ... }
            start = text.find("{")
            end = text.rfind("}")
            if start != -1 and end != -1 and end > start:
                try:
                    return json.loads(text[start:end+1])
                except Exception:
                    logger.exception("Failed to parse JSON after sanitization")
                    raise ValueError("LLM produced invalid JSON")
            logger.exception("LLM returned non-JSON text and could not sanitize")
            raise ValueError("LLM produced non-JSON response")

    def validate_response(self, response: Any, schema: Optional[Dict[str, Any]] = None) -> bool:
        # basic validation: if schema provided, ensure required keys exist
        if schema and isinstance(response, dict):
            for k in schema.get("required", []):
                if k not in response:
                    return False
        return True
