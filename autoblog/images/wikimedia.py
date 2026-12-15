from __future__ import annotations

import html
import re
from dataclasses import dataclass
from urllib.parse import quote, urlparse

import requests


API_URL = "https://commons.wikimedia.org/w/api.php"
ALLOWED_LICENSE_MARKERS = ("cc0", "public domain", "cc by", "cc by-sa")


class CommonsError(RuntimeError):
    """Raised when Wikimedia Commons cannot provide a safely attributable image."""


@dataclass(frozen=True)
class CommonsImage:
    image_url: str
    page_url: str
    page_title: str
    alt_text: str
    artist: str
    license_name: str
    license_url: str


def _metadata_value(metadata: dict, key: str) -> str:
    value = metadata.get(key, {})
    if isinstance(value, dict):
        value = value.get("value", "")
    if not isinstance(value, str):
        return ""
    value = re.sub(r"<[^>]*>", " ", value)
    return html.unescape(re.sub(r"\s+", " ", value)).strip()


def _allowed_license(name: str) -> bool:
    normalized = name.casefold()
    if "noncommercial" in normalized or re.search(r"\bnc\b", normalized):
        return False
    if "noderivatives" in normalized or re.search(r"\bnd\b", normalized):
        return False
    return any(marker in normalized for marker in ALLOWED_LICENSE_MARKERS)


class WikimediaCommonsProvider:
    def __init__(self, timeout: int = 20, session: requests.Session | None = None):
        self.timeout = timeout
        self.session = session or requests.Session()

    def search(self, query: str) -> CommonsImage:
        query = query.strip()
        if not query:
            raise CommonsError("A search topic is required for Wikimedia Commons.")
        params = {
            "action": "query",
            "generator": "search",
            "gsrsearch": query,
            "gsrnamespace": 6,
            "gsrlimit": 20,
            "prop": "imageinfo",
            "iiprop": "url|extmetadata|mime",
            "iiurlwidth": 1280,
            "format": "json",
            "formatversion": 2,
        }
        try:
            response = self.session.get(
                API_URL,
                params=params,
                timeout=self.timeout,
                headers={"User-Agent": "CloudexifyAutoBlog/0.3 (Wikimedia Commons attribution client)"},
            )
            response.raise_for_status()
            payload = response.json()
        except requests.RequestException as exc:
            raise CommonsError(f"Wikimedia Commons request failed: {type(exc).__name__}.") from exc
        except ValueError as exc:
            raise CommonsError("Wikimedia Commons returned invalid JSON.") from exc

        pages = payload.get("query", {}).get("pages", [])
        for page in pages:
            title = str(page.get("title", "")).strip()
            infos = page.get("imageinfo", [])
            if not title or not infos:
                continue
            info = infos[0]
            mime = str(info.get("mime", ""))
            if mime not in {"image/jpeg", "image/png", "image/webp", "image/gif"}:
                continue
            metadata = info.get("extmetadata", {})
            license_name = _metadata_value(metadata, "LicenseShortName")
            license_url = _metadata_value(metadata, "LicenseUrl")
            if not _allowed_license(license_name):
                continue
            image_url = str(info.get("thumburl") or info.get("url") or "")
            parsed_image = urlparse(image_url)
            if parsed_image.scheme != "https" or parsed_image.hostname != "upload.wikimedia.org":
                continue
            if license_url and not license_url.startswith("https://"):
                continue
            artist = _metadata_value(metadata, "Artist") or _metadata_value(metadata, "Credit") or "Unknown creator"
            alt_text = _metadata_value(metadata, "ObjectName") or title.removeprefix("File:")
            page_url = "https://commons.wikimedia.org/wiki/" + quote(title.replace(" ", "_"), safe="/:_()")
            license_url = license_url or page_url
            return CommonsImage(
                image_url=image_url,
                page_url=page_url,
                page_title=title,
                alt_text=alt_text[:200],
                artist=artist[:300],
                license_name=license_name,
                license_url=license_url,
            )
        raise CommonsError("No suitable openly licensed raster image was found on Wikimedia Commons.")
