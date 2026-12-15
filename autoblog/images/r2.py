from __future__ import annotations

import os
import re
from urllib.parse import urlparse

import requests


class R2StorageError(RuntimeError):
    pass


def image_extension(data: bytes) -> tuple[str, str]:
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png", "png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg", "jpg"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "image/webp", "webp"
    raise R2StorageError("Unsupported image file format.")


class R2Storage:
    def __init__(self):
        self.account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
        self.access_key = os.getenv("R2_ACCESS_KEY_ID", "").strip()
        self.secret_key = os.getenv("R2_SECRET_ACCESS_KEY", "").strip()
        self.bucket = os.getenv("R2_BUCKET_NAME", "").strip()
        self.public_url = os.getenv("R2_PUBLIC_BASE_URL", "").strip().rstrip("/")
        parsed = urlparse(self.public_url)
        if not all((self.account_id, self.access_key, self.secret_key, self.bucket)):
            raise R2StorageError("R2 requires account ID, access key, secret key and bucket name.")
        if parsed.scheme != "https" or not parsed.hostname or parsed.query or parsed.fragment:
            raise R2StorageError("R2_PUBLIC_BASE_URL must be a public HTTPS base URL.")
        try:
            import boto3
            from botocore.config import Config
        except ImportError as exc:
            raise R2StorageError("Install the Cloudflare extra: pip install 'cloudexify-autoblog[cloudflare]'.") from exc
        self.client = boto3.client(
            "s3", endpoint_url=f"https://{self.account_id}.r2.cloudflarestorage.com",
            aws_access_key_id=self.access_key, aws_secret_access_key=self.secret_key,
            region_name="auto", config=Config(retries={"max_attempts": 3, "mode": "standard"}),
        )

    def upload(self, article_slug: str, data: bytes) -> str:
        mime, ext = image_extension(data)
        slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", article_slug).strip("-")[:80] or "article"
        key = f"autoblog/{slug}/cover.{ext}"
        try:
            self.client.put_object(Bucket=self.bucket, Key=key, Body=data, ContentType=mime,
                                   CacheControl="public, max-age=31536000, immutable")
            self.client.head_object(Bucket=self.bucket, Key=key)
        except Exception as exc:
            raise R2StorageError(f"R2 upload or object verification failed: {type(exc).__name__}") from exc
        public_url = f"{self.public_url}/{key}"
        try:
            with requests.get(public_url, timeout=25, stream=True, allow_redirects=True) as response:
                if response.status_code != 200:
                    raise R2StorageError(f"R2 public URL returned HTTP {response.status_code}.")
                final = urlparse(response.url)
                if final.scheme != "https" or not final.hostname:
                    raise R2StorageError("R2 public URL redirected to a non-HTTPS destination.")
                first = next(response.iter_content(chunk_size=16), b"")
                if first[:16] != data[:16]:
                    raise R2StorageError("R2 public URL did not return the uploaded image bytes.")
        except requests.RequestException as exc:
            raise R2StorageError(f"R2 public URL verification failed: {type(exc).__name__}") from exc
        return public_url
