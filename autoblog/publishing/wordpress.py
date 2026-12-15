from __future__ import annotations

import os
import re
from urllib.parse import urlparse

import requests
from requests.auth import HTTPBasicAuth


class WordPressError(RuntimeError):
    """Raised when WordPress REST publishing fails."""


class WordPressPublisher:
    def __init__(self, category_ids: dict[str, int] | None = None,
                 tag_ids: dict[str, int] | None = None, session: requests.Session | None = None):
        self.site_url = os.getenv("WORDPRESS_SITE_URL", "").strip().rstrip("/")
        self.username = os.getenv("WORDPRESS_USERNAME", "").strip()
        self.app_password = os.getenv("WORDPRESS_APP_PASSWORD", "").strip()
        parsed = urlparse(self.site_url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise WordPressError("WORDPRESS_SITE_URL must be a valid HTTPS site URL.")
        if not self.username or not self.app_password:
            raise WordPressError("WORDPRESS_USERNAME and WORDPRESS_APP_PASSWORD are required.")
        self.api = self.site_url + "/wp-json/wp/v2"
        self.auth = HTTPBasicAuth(self.username, self.app_password)
        self.category_ids = self._normalize_ids(category_ids or {}, "category")
        self.tag_ids = self._normalize_ids(tag_ids or {}, "tag")
        self.session = session or requests.Session()

    @staticmethod
    def _normalize_ids(values: dict[str, int], label: str) -> dict[str, int]:
        normalized = {}
        for name, raw_id in values.items():
            try:
                item_id = int(raw_id)
            except (TypeError, ValueError) as exc:
                raise WordPressError(f"WordPress {label} ID for '{name}' must be a positive integer.") from exc
            if not isinstance(name, str) or not name.strip() or item_id < 1:
                raise WordPressError(f"WordPress {label} mappings require names and positive IDs.")
            normalized[name.strip().casefold()] = item_id
        return normalized

    @staticmethod
    def _slug(title: str) -> str:
        return re.sub(r"[^a-z0-9]+", "-", title.casefold()).strip("-")[:180]

    def publish(self, article: dict, draft: bool = True) -> dict:
        category_name = str(article.get("category", "")).strip().casefold()
        category_id = self.category_ids.get(category_name)
        if category_id is None:
            raise WordPressError(
                f"No WordPress category ID is configured for '{article.get('category', '')}'."
            )
        slug = self._slug(str(article["title"]))
        try:
            existing = self.session.get(
                self.api + "/posts",
                params={"slug": slug, "status": "any", "_fields": "id,link,slug,status"},
                auth=self.auth,
                timeout=30,
            )
            existing.raise_for_status()
            posts = existing.json()
            if isinstance(posts, list) and posts:
                post = posts[0]
                return {"status": "already_exists", "post": {"url": post.get("link"), "id": post.get("id")}}

            tag_ids = [
                self.tag_ids[tag.strip().casefold()]
                for tag in article.get("tags", [])
                if isinstance(tag, str) and tag.strip() and tag.strip().casefold() in self.tag_ids
            ]
            payload = {
                "title": article["title"],
                "content": article["body_html"],
                "excerpt": article["description"],
                "slug": slug,
                "status": "draft" if draft else "publish",
                "categories": [category_id],
            }
            if tag_ids:
                payload["tags"] = tag_ids
            response = self.session.post(
                self.api + "/posts",
                json=payload,
                auth=self.auth,
                timeout=45,
            )
            response.raise_for_status()
            post = response.json()
        except requests.RequestException as exc:
            raise WordPressError(f"WordPress REST request failed: {type(exc).__name__}.") from exc
        except ValueError as exc:
            raise WordPressError("WordPress returned an invalid API response.") from exc

        if not isinstance(post, dict) or not post.get("id") or not post.get("link"):
            raise WordPressError("WordPress response did not contain a post ID and public URL.")
        return {
            "status": "draft" if draft else "published",
            "post": {"id": post["id"], "url": post["link"]},
        }
