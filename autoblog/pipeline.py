from __future__ import annotations

import json
import os
import re
from html import escape
from pathlib import Path

from autoblog.content.generator import generate
from autoblog.quality import validate_article
from autoblog.research.rss import collect
from autoblog.state import create_state_store


def choose_topic(cfg: dict, topic: str | None = None) -> tuple[str, str]:
    if topic:
        return topic, ""
    research = cfg.get("research", {})
    if not research.get("enabled", True):
        raise RuntimeError("RSS research is disabled; supply --topic to run manually.")
    candidates = collect(research.get("feeds", []),
                         int(research.get("max_age_hours", 72)),
                         int(research.get("request_timeout_seconds", 20)),
                         int(research.get("max_candidates", 20)))
    if candidates:
        candidate = candidates[0]
        return candidate.title, f"Source: {candidate.source}\nURL: {candidate.url}\n{candidate.summary}"
    raise RuntimeError("No topic supplied and no eligible RSS candidates were found.")


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")[:70] or "article"


def _add_cover_image(article: dict, cfg: dict, slug: str, dry_run: bool) -> str | None:
    image_cfg = cfg.get("images", {})
    mode = image_cfg.get("mode", "none")
    if mode == "none":
        return None
    if mode == "wikimedia":
        from autoblog.images.wikimedia import WikimediaCommonsProvider

        image = WikimediaCommonsProvider(timeout=int(cfg.get('research', {}).get('request_timeout_seconds', 20))).search(
            f"{article['title']} {cfg['app']['niche']}"
        )
        attribution_path = Path("out", f"{slug}-image-attribution.json")
        attribution_path.parent.mkdir(parents=True, exist_ok=True)
        attribution_path.write_text(json.dumps({
            "provider": "Wikimedia Commons",
            "image_url": image.image_url,
            "file_page": image.page_url,
            "file_title": image.page_title,
            "artist": image.artist,
            "license": image.license_name,
            "license_url": image.license_url,
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        if image_cfg.get("insert_in_article", True):
            image_html = (
                f'<p><img src="{escape(image.image_url, quote=True)}" '
                f'alt="{escape(image.alt_text, quote=True)}" loading="lazy"></p>\\n'
                f'<p>Image: <a href="{escape(image.page_url, quote=True)}">'
                f'{escape(image.page_title)}</a> by {escape(image.artist)}; '
                f'licensed under <a href="{escape(image.license_url, quote=True)}">'
                f'{escape(image.license_name)}</a>.</p>\\n'
            )
            article["body_html"] = image_html + article["body_html"]
        return str(attribution_path)
    if mode != "cloudflare":
        raise RuntimeError(f"Unsupported image mode: {mode}")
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
    state = create_state_store(cfg)
    existing_titles = state.titles()
    title, source_text = choose_topic(cfg, topic)
    article = generate(cfg, title, source_text)
    errors = validate_article(article, cfg, existing_titles)
    if errors:
        raise RuntimeError("Quality gate rejected article:\n- " + "\n- ".join(errors))

    Path("out").mkdir(exist_ok=True)
    slug = _slug(article["title"])
    image_path = _add_cover_image(article, cfg, slug, dry_run)
    errors = validate_article(article, cfg, existing_titles)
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

    mode = cfg["app"]["publish_mode"]
    publishing = cfg["publishing"]
    if publishing.get("platform", "blogger") == "wordpress":
        from autoblog.publishing.wordpress import WordPressPublisher

        wordpress = publishing.get("wordpress", {})
        publisher = WordPressPublisher(
            category_ids=wordpress.get("category_ids", {}),
            tag_ids=wordpress.get("tag_ids", {}),
        )
    else:
        from autoblog.publishing.blogger import BloggerPublisher

        publisher = BloggerPublisher()
    result = publisher.publish(article, draft=(mode == "draft"))
    state.record(article, result)
    return {"status": result["status"], "title": article["title"],
            "url": result.get("post", {}).get("url"), "image": str(image_path) if image_path else None}
