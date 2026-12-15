from __future__ import annotations

import os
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
    if not research.get("enabled", True):
        raise RuntimeError("RSS research is disabled; supply --topic to run manually.")
    candidates = collect(research.get("feeds", []),
                         int(research.get("max_age_hours", 72)),
                         int(research.get("request_timeout_seconds", 20)),\n                         int(research.get("max_candidates", 20)))
    if candidates:
        candidate = candidates[0]
        return candidate.title, f"Source: {candidate.source}\nURL: {candidate.url}\n{candidate.summary}"
    raise RuntimeError("No topic supplied and no eligible RSS candidates were found.")


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")[:70] or "article"


def _add_cover_image(article: dict, cfg: dict, slug: str, dry_run: bool) -> str | None:
    image_cfg = cfg.get("images", {})
    if image_cfg.get("mode", "none") != "cloudflare":
        return None
    from autoblog.images.cloudflare import CloudflareImageProvider
    from autoblog.images.r2 import R2Storage, image_extension

    prompt = str(article.get("image_prompt") or (
        f"Create a high-quality, publication-ready editorial cover image for an article titled: {article['title']}. "
        f"Subject area: {cfg['app']['niche']}. Audience: {cfg['app']['audience']}. "
        "Use a clear central subject, polished natural lighting, landscape 16:9 composition. "
        "No text, letters, logos, watermarks, UI, charts with invented values, or misleading claims."
    ))
    data = CloudflareImageProvider.from_env(os.getenv("CF_IMAGE_MODEL") or image_cfg.get("model")).generate(prompt)
    mime, ext = image_extension(data)
    image_path = Path("out", f"{slug}-cover.{ext}")
    image_path.parent.mkdir(parents=True, exist_ok=True)
    image_path.write_bytes(data)

    if dry_run:
        source = image_path.name
    else:
        source = R2Storage().upload(slug, data)
    if image_cfg.get("insert_in_article", True):
        article["body_html"] = (
            f'<p><img src="{escape(source, quote=True)}" alt="{escape(article["title"], quote=True)}" loading="lazy"></p>\n'
            + article["body_html"]
        )
    return str(image_path)


def run(cfg: dict, topic: str | None = None, dry_run: bool = True) -> dict:
    title, source_text = choose_topic(cfg, topic)
    article = generate(cfg, title, source_text)
    state = StateStore()
    errors = validate_article(article, cfg, state.titles())
    if errors:
        raise RuntimeError("Quality gate rejected article:\n- " + "\n- ".join(errors))

    Path("out").mkdir(exist_ok=True)
    slug = _slug(article["title"])
    image_path = _add_cover_image(article, cfg, slug, dry_run)
    errors = validate_article(article, cfg, state.titles())
    if errors:
        raise RuntimeError("Final quality gate rejected article:\n- " + "\n- ".join(errors))

    safe_title = escape(article["title"])
    preview = f"<!doctype html><html lang=\"en\"><meta charset=\"utf-8\"><title>{safe_title}</title><body><h1>{safe_title}</h1>{article['body_html']}</body></html>"
    Path("out", f"{slug}.html").write_text(preview, encoding="utf-8")
    if dry_run:
        result = {"status": "dry_run", "title": article["title"], "preview": f"out/{slug}.html"}
        if image_path:
            result["image"] = image_path
        return result

    from autoblog.publishing.blogger import BloggerPublisher
    mode = cfg["app"]["publish_mode"]
    result = BloggerPublisher().publish(article, draft=(mode == "draft"))
    state.record(article, result)
    return {"status": result["status"], "title": article["title"],
            "url": result.get("post", {}).get("url"), "image": str(image_path) if image_path else None}
