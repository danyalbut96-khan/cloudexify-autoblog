from __future__ import annotations

import json
import os
from typing import Any

from google import genai
from google.genai import types

from autoblog.providers.base import ProviderError


class GeminiProvider:
    def __init__(self, model: str = "gemini-3.5-flash-lite", api_key: str | None = None):
        key = (api_key or os.getenv("GEMINI_API_KEY", "")).strip()
        if not key:
            raise ProviderError("GEMINI_API_KEY is required for Gemini.")
        try:
            self.client = genai.Client(api_key=key)
        except Exception as exc:
            raise ProviderError(f"Gemini client initialization failed: {type(exc).__name__}: {exc}") from exc
        self.model = model

    def generate_article(self, prompt: str, max_output_tokens: int = 8192,
                         temperature: float = 0.4) -> dict[str, Any]:
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    max_output_tokens=max_output_tokens,
                    temperature=temperature,
                ),
            )
            payload = json.loads(response.text or "")
        except Exception as exc:
            raise ProviderError(f"Gemini generation failed: {type(exc).__name__}: {exc}") from exc
        if not isinstance(payload, dict):
            raise ProviderError("The model response must be a JSON object.")
        return payload
