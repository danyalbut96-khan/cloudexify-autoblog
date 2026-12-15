from __future__ import annotations

import json
from pathlib import Path


class StateError(RuntimeError):
    pass


class StateStore:
    def __init__(self, path: str | Path = "data/state.json"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.exists():
            try:
                self.data = json.loads(self.path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise StateError(f"State file is unreadable; refusing to reset history: {exc}") from exc
            if not isinstance(self.data, dict) or not isinstance(self.data.get("published"), list):
                raise StateError("State file has an invalid structure; refusing to reset history.")
        else:
            self.data = {"published": []}

    def titles(self) -> set[str]:
        return {str(item.get("title", "")).casefold() for item in self.data["published"]}

    def record(self, article: dict, result: dict) -> None:
        post = result.get("post", {})
        self.data["published"].append({
            "title": article["title"], "category": article["category"],
            "status": result.get("status"), "post_id": post.get("id"),
            "url": post.get("url"),
        })
        self.path.write_text(json.dumps(self.data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
