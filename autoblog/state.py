from __future__ import annotations

import json
import os
import re
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlparse

import requests


class StateError(RuntimeError):
    pass


def _title_key(value: str) -> str:
    return " ".join(str(value).split()).casefold()


class StateStore:
    def __init__(self, path: str | Path = "data/state.json"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.exists():
            try:
                self.data = json.loads(self.path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise StateError("State file is unreadable; refusing to reset history.") from exc
            if not isinstance(self.data, dict) or not isinstance(self.data.get("published"), list):
                raise StateError("State file has an invalid structure; refusing to reset history.")
        else:
            self.data = {"published": []}

    def entries(self) -> list[dict]:
        return [item for item in self.data["published"] if isinstance(item, dict)]

    def titles(self) -> set[str]:
        return {_title_key(item.get("title", "")) for item in self.entries()}

    def record(self, article: dict, result: dict) -> None:
        post = result.get("post", {})
        title_key = _title_key(article["title"])
        entry = {
            "title": article["title"], "title_key": title_key, "category": article["category"],
            "status": result.get("status"), "post_id": post.get("id"),
            "url": post.get("url"), "updated_at": datetime.now(UTC).isoformat(),
        }
        for existing in self.data["published"]:
            if isinstance(existing, dict) and _title_key(existing.get("title", "")) == title_key:
                existing.update(entry)
                break
        else:
            self.data["published"].append(entry)
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        temporary.write_text(json.dumps(self.data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        temporary.replace(self.path)


class SupabaseStateStore:
    def __init__(self, blog_key: str, table: str = "autoblog_state",
                 url: str | None = None, service_role_key: str | None = None,
                 session: requests.Session | None = None):
        self.url = (url or os.getenv("SUPABASE_URL", "")).strip().rstrip("/")
        self.service_role_key = (service_role_key or os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")).strip()
        self.blog_key = blog_key.strip()
        self.table = table.strip()
        parsed = urlparse(self.url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise StateError("SUPABASE_URL must be a valid HTTPS project URL.")
        if not self.service_role_key:
            raise StateError("SUPABASE_SERVICE_ROLE_KEY is required for durable state.")
        if not self.blog_key:
            raise StateError("state.supabase.blog_key must be a non-empty identifier.")
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", self.table):
            raise StateError("Supabase state table name contains unsupported characters.")
        self.session = session or requests.Session()
        self.endpoint = f"{self.url}/rest/v1/{self.table}"

    @property
    def headers(self) -> dict[str, str]:
        return {
            "apikey": self.service_role_key,
            "Authorization": f"Bearer {self.service_role_key}",
            "Content-Type": "application/json",
        }

    def _check(self, response: requests.Response) -> None:
        if response.status_code >= 400:
            raise StateError(
                f"Supabase state request failed ({response.status_code}). "
                "Check the table schema, API permissions and service-role key."
            )

    def entries(self) -> list[dict]:
        try:
            response = self.session.get(
                self.endpoint,
                params={"select": "title,category,status,post_id,url,updated_at", "blog_key": f"eq.{self.blog_key}"},
                headers=self.headers,
                timeout=30,
            )
            self._check(response)
            rows = response.json()
        except requests.RequestException as exc:
            raise StateError(f"Supabase state lookup failed: {type(exc).__name__}.") from exc
        except ValueError as exc:
            raise StateError("Supabase returned invalid state JSON.") from exc
        if not isinstance(rows, list):
            raise StateError("Supabase state lookup returned an unexpected response.")
        return [row for row in rows if isinstance(row, dict)]

    def titles(self) -> set[str]:
        return {_title_key(row.get("title", "")) for row in self.entries()}

    def record(self, article: dict, result: dict) -> None:
        post = result.get("post", {})
        payload = [{
            "blog_key": self.blog_key,
            "title": article["title"],
            "title_key": _title_key(article["title"]),
            "category": article["category"],
            "status": result.get("status"),
            "post_id": str(post.get("id")) if post.get("id") is not None else None,
            "url": post.get("url"),
            "updated_at": datetime.now(UTC).isoformat(),
        }]
        headers = self.headers | {"Prefer": "resolution=merge-duplicates,return=minimal"}
        try:
            response = self.session.post(
                self.endpoint,
                params={"on_conflict": "blog_key,title_key"},
                json=payload,
                headers=headers,
                timeout=30,
            )
            self._check(response)
        except requests.RequestException as exc:
            raise StateError(f"Supabase state write failed: {type(exc).__name__}.") from exc


def create_state_store(cfg: dict):
    state_cfg = cfg.get("state", {})
    backend = state_cfg.get("backend", "local")
    if backend == "local":
        return StateStore(state_cfg.get("path", "data/state.json"))
    if backend == "supabase":
        supabase_cfg = state_cfg.get("supabase", {})
        return SupabaseStateStore(
            blog_key=str(supabase_cfg.get("blog_key", "")),
            table=str(supabase_cfg.get("table", "autoblog_state")),
        )
    raise StateError(f"Unsupported state backend: {backend}")
