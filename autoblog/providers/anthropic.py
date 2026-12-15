from __future__ import annotations

import json
import os
from typing import Any

from autoblog.providers.base import ProviderError


class AnthropicProvider:
    def __init__(self, model: str, api_key: str | None = None):
        key = api_key or os.getenv("ANTHROPIC_API_KEY", "").strip()
        if not key:
            raise ProviderError("ANTHROPIC_API_KEY is required for Anthropic.")
        if not model.strip():
            raise ProviderError("An Anthropic model identifier must be configured.")
        try:
            from anthropic import Anthropic
        except ImportError as exc:
            raise ProviderError("Install the Anthropic extra: pip install 'cloudexify-autoblog[anthropic]'.") from exc
        try:
            self.client = Anthropic(api_key=key)
        except Exception as exc:
            raise ProviderError(f"Anthropic client initialization failed: {type(exc).__name__}: {exc}") from exc
        self.model = model

    def generate_article(self, prompt: str, max_output_tokens: int = 8192,
                         temperature: float = 0.4) -> dict[str, Any]:
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_output_tokens,
                temperature=temperature,
                messages=[{"role": "user", "content": prompt}],
            )
            text = "\n".join(
                block.text for block in response.content
                if getattr(block, "type", "") == "text" and isinstance(getattr(block, "text", None), str)
            )
            payload = json.loads(text)
        except Exception as exc:
            raise ProviderError(f"Anthropic generation failed: {type(exc).__name__}: {exc}") from exc
        if not isinstance(payload, dict):
            raise ProviderError("The Anthropic response must be a JSON object.")
        return payload
