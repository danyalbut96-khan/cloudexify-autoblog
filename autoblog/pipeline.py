from __future__ import annotations

import re
from html import escape
from pathlib import Path

from autoblog.content.generator import generate
from autoblog.quality import validate_article
from autoblog.research.rss import collect
from autoblog.state import StateStore


def choose_topic(cfg: dict, topic: str | None = None) -> tuple[str, str]:
    if topic:
        return topic, ""
    research = cfg.get("research", {})
    candidates = collect(research.get("feeds", []),
                         int(research.get("max_age_hours", 72)),
                         int(research.get("request_timeout_seconds", 20)))
    if candidates:
        candidate = candidates[0]
        return candidate.title, f"Source: {candidate.source}\nURL: {candidate.url}\n{candidate.summary}"
    raise RuntimeError("No topic supplied and no eligible RSS candidates were found.")


def run(cfg: dict, topic: str | None = None, dry_run: bool = True) -> dict:
    title, source_text = choose_topic(cfg, topic)
    article = generate(cfg, title, source_text)
    state = StateStore()
    errors = validate_article(article, cfg, state.titles())
    if errors:
        raise RuntimeError("Quality gate rejected article:\n- " + "\n- ".join(errors))

    Path("out").mkdir(exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", article["title"].lower()).strip("-")[:70] or "article"
    safe_title = escape(article["title"])
    preview = f"<!doctype html><html lang=\"en\"><meta charset=\"utf-8\"><title>{safe_title}</title><body><h1>{safe_title}</h1>{article['body_html']}</body></html>"
    Path("out", f"{slug}.html").write_text(preview, encoding="utf-8")
    if dry_run:
        return {"status": "dry_run", "title": article["title"], "preview": f"out/{slug}.html"}

    from autoblog.publishing.blogger import BloggerPublisher
    mode = cfg["app"]["publish_mode"]
    result = BloggerPublisher().publish(article, draft=(mode == "draft"))
    state.record(article, result)
    return {"status": result["status"], "title": article["title"], "url": result.get("post", {}).get("url")}
