from __future__ import annotations

import base64
import os
import time

import requests


class CloudflareImageError(RuntimeError):
    pass


def _is_image(data: bytes) -> bool:
    return (data.startswith(b"\x89PNG\r\n\x1a\n") or data.startswith(b"\xff\xd8\xff")
            or (data.startswith(b"RIFF") and data[8:12] == b"WEBP")
            or data.startswith((b"GIF87a", b"GIF89a")))


class CloudflareImageProvider:
    def __init__(self, account_id: str, api_token: str, model: str):
        self.account_id, self.api_token, self.model = account_id, api_token, model

    @classmethod
    def from_env(cls, model: str | None = None):
        account = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
        token = os.getenv("CLOUDFLARE_API_TOKEN", "").strip()
        if not account or not token:
            raise CloudflareImageError("Set CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN to enable image generation.")
        return cls(account, token, model or os.getenv("CF_IMAGE_MODEL", "@cf/black-forest-labs/flux-2-dev"))

    def generate(self, prompt: str) -> bytes:
        url = f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run/{self.model}"
        headers = {"Authorization": f"Bearer {self.api_token}", "Accept": "image/*, application/json"}
        for attempt in range(3):
            try:
                if "flux-2" in self.model:
                    fields = {"prompt": (None, prompt), "width": (None, "1280"), "height": (None, "768")}
                    response = requests.post(url, headers=headers, files=fields, timeout=180)
                else:
                    response = requests.post(url, headers=headers, json={"prompt": prompt}, timeout=180)
            except requests.RequestException as exc:
                if attempt == 2:
                    raise CloudflareImageError(f"Cloudflare AI request failed: {type(exc).__name__}") from exc
                time.sleep(2 ** attempt)
                continue
            if response.status_code == 429 and attempt < 2:
                time.sleep(min(20, 3 * (attempt + 1)))
                continue
            if response.status_code in (401, 403):
                raise CloudflareImageError(f"Cloudflare AI credentials/permissions rejected (HTTP {response.status_code}).")
            if response.status_code != 200:
                raise CloudflareImageError(f"Cloudflare AI returned HTTP {response.status_code}: {response.text[:200]}")
            data = response.content
            if not _is_image(data):
                try:
                    payload = response.json()
                    encoded = payload.get("result", {}).get("image") if isinstance(payload.get("result"), dict) else None
                    data = base64.b64decode(encoded, validate=True)
                except Exception as exc:
                    raise CloudflareImageError("Cloudflare AI response did not contain a valid image.") from exc
            if not 2048 <= len(data) <= 15_000_000 or not _is_image(data):
                raise CloudflareImageError("Generated image failed file signature or size validation.")
            return data
        raise CloudflareImageError("Cloudflare AI request failed after retries.")
