from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import yaml


class ConfigError(ValueError):
    """Raised when project configuration is missing or invalid."""


def _integer(value: Any, name: str, minimum: int, maximum: int) -> int:
    if isinstance(value, bool):
        raise ConfigError(f"{name} must be an integer between {minimum} and {maximum}.")
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ConfigError(f"{name} must be an integer between {minimum} and {maximum}.") from exc
    if parsed < minimum or parsed > maximum:
        raise ConfigError(f"{name} must be an integer between {minimum} and {maximum}.")
    return parsed


def load_config(path: str | Path = "config/settings.yml") -> dict[str, Any]:
    config_path = Path(path)
    if not config_path.exists():
        example = config_path.with_name("settings.example.yml")
        raise ConfigError(
            f"Configuration not found: {config_path}. Run 'autoblog init' or copy {example} to {config_path}."
        )
    try:
        data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ConfigError(f"Invalid YAML in {config_path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError("The configuration root must be a YAML mapping.")
    llm = data.setdefault("llm", {})
    if isinstance(llm, dict):
        provider = llm.get("provider", "gemini")
        model_key = "GEMINI_MODEL" if provider == "gemini" else "ANTHROPIC_MODEL"
        model_override = os.getenv(model_key, "").strip()
        if model_override:
            llm["model"] = model_override
    validate_config(data)
    return data


def validate_config(cfg: dict[str, Any]) -> None:
    if not isinstance(cfg, dict):
        raise ConfigError("The configuration root must be a YAML mapping.")

    required = ("app", "content", "llm", "publishing", "quality")
    missing = [key for key in required if not isinstance(cfg.get(key), dict)]
    if missing:
        raise ConfigError(f"Missing configuration sections: {', '.join(missing)}")

    app, content, llm = cfg["app"], cfg["content"], cfg["llm"]
    for key in ("name", "language", "audience", "niche", "timezone", "publish_mode"):
        value = app.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ConfigError(f"app.{key} must be a non-empty string.")
    if app["publish_mode"] not in {"draft", "live"}:
        raise ConfigError("app.publish_mode must be 'draft' or 'live'.")

    categories = content.get("categories")
    if (not isinstance(categories, list) or not categories
            or not all(isinstance(item, str) and item.strip() for item in categories)):
        raise ConfigError("content.categories must be a non-empty list of category names.")
    normalized_categories = [item.strip().casefold() for item in categories]
    if len(normalized_categories) != len(set(normalized_categories)):
        raise ConfigError("content.categories must not contain duplicate names.")
    default_category = content.get("default_category")
    if not isinstance(default_category, str) or default_category not in categories:
        raise ConfigError("content.default_category must exist in content.categories.")

    article_type = content.get("article_type", "evergreen")
    if not isinstance(article_type, str) or not article_type.strip():
        raise ConfigError("content.article_type must be a non-empty string.")
    for key in ("tone", "system_instructions"):
        if key in content and not isinstance(content[key], str):
            raise ConfigError(f"content.{key} must be a string.")

    low = _integer(content.get("min_words", 0), "content.min_words", 100, 10000)
    high = _integer(content.get("max_words", 0), "content.max_words", 100, 20000)
    if high < low:
        raise ConfigError("content.max_words must be greater than or equal to content.min_words.")
    min_headings = _integer(content.get("min_headings", 3), "content.min_headings", 1, 30)

    provider = llm.get("provider", "gemini")
    if provider not in {"gemini", "anthropic"}:
        raise ConfigError("llm.provider must be 'gemini' or 'anthropic'.")
    model = llm.get("model", "")
    if not isinstance(model, str) or not model.strip():
        raise ConfigError("llm.model must be a non-empty model identifier for the selected provider.")
    fallback = llm.get("fallback", {"enabled": False})
    if not isinstance(fallback, dict):
        raise ConfigError("llm.fallback must be a YAML mapping.")
    if not isinstance(fallback.get("enabled", False), bool):
        raise ConfigError("llm.fallback.enabled must be true or false.")
    if fallback.get("enabled", False):
        fallback_provider = fallback.get("provider")
        fallback_model = fallback.get("model")
        if fallback_provider not in {"gemini", "anthropic"} or fallback_provider == provider:
            raise ConfigError("llm.fallback.provider must be a different supported provider.")
        if not isinstance(fallback_model, str) or not fallback_model.strip():
            raise ConfigError("llm.fallback.model must be set when fallback is enabled.")
    _integer(llm.get("max_output_tokens", 8192), "llm.max_output_tokens", 256, 32768)
    temperature = llm.get("temperature", 0.4)
    if isinstance(temperature, bool) or not isinstance(temperature, (int, float)) or not 0 <= temperature <= 2:
        raise ConfigError("llm.temperature must be a number between 0 and 2.")

    platform = cfg["publishing"].get("platform")
    if platform not in {"blogger", "wordpress"}:
        raise ConfigError("publishing.platform must be 'blogger' or 'wordpress'.")
    if platform == "wordpress":
        wordpress = cfg["publishing"].get("wordpress", {})
        if not isinstance(wordpress, dict):
            raise ConfigError("publishing.wordpress must be a YAML mapping.")
        category_ids = wordpress.get("category_ids", {})
        if not isinstance(category_ids, dict):
            raise ConfigError("publishing.wordpress.category_ids must be a mapping of category names to IDs.")
        missing_categories = [name for name in categories if name not in category_ids]
        if missing_categories:
            raise ConfigError("Missing WordPress category IDs for: " + ", ".join(missing_categories))
        for name, value in category_ids.items():
            _integer(value, f"publishing.wordpress.category_ids.{name}", 1, 2147483647)
        tag_ids = wordpress.get("tag_ids", {})
        if not isinstance(tag_ids, dict):
            raise ConfigError("publishing.wordpress.tag_ids must be a mapping of tag names to IDs.")
        for name, value in tag_ids.items():
            _integer(value, f"publishing.wordpress.tag_ids.{name}", 1, 2147483647)

    research = cfg.setdefault("research", {})
    if not isinstance(research, dict):
        raise ConfigError("research must be a YAML mapping.")
    if not isinstance(research.get("enabled", True), bool):
        raise ConfigError("research.enabled must be true or false.")
    _integer(research.get("max_age_hours", 72), "research.max_age_hours", 1, 8760)
    _integer(research.get("max_candidates", 20), "research.max_candidates", 1, 500)
    _integer(research.get("request_timeout_seconds", 20), "research.request_timeout_seconds", 1, 120)
    feeds = research.get("feeds", [])
    if not isinstance(feeds, list):
        raise ConfigError("research.feeds must be a list.")
    for index, feed in enumerate(feeds):
        if not isinstance(feed, dict):
            raise ConfigError(f"research.feeds[{index}] must be a mapping.")
        name, url = feed.get("name", ""), feed.get("url", "")
        parsed = urlparse(str(url))
        if not isinstance(name, str) or not name.strip():
            raise ConfigError(f"research.feeds[{index}].name must be a non-empty string.")
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise ConfigError(f"research.feeds[{index}].url must be a valid HTTPS URL.")
        _integer(feed.get("weight", 1), f"research.feeds[{index}].weight", 1, 100)

    images = cfg.setdefault("images", {"mode": "none"})
    if not isinstance(images, dict) or images.get("mode", "none") not in {"none", "cloudflare", "wikimedia"}:
        raise ConfigError("images.mode must be 'none', 'cloudflare' or 'wikimedia'.")
    if images.get("mode") == "cloudflare":
        model = images.get("model", "")
        if not isinstance(model, str) or not model.strip():
            raise ConfigError("images.model must be set when images.mode is 'cloudflare'.")
    if "insert_in_article" in images and not isinstance(images["insert_in_article"], bool):
        raise ConfigError("images.insert_in_article must be true or false.")

    state = cfg.setdefault("state", {"backend": "local"})
    if not isinstance(state, dict):
        raise ConfigError("state must be a YAML mapping.")
    backend = state.get("backend", "local")
    if backend not in {"local", "supabase"}:
        raise ConfigError("state.backend must be 'local' or 'supabase'.")
    if backend == "local":
        state_path = state.get("path", "data/state.json")
        if not isinstance(state_path, str) or not state_path.strip():
            raise ConfigError("state.path must be a non-empty path.")
    if backend == "supabase":
        supabase = state.get("supabase", {})
        if not isinstance(supabase, dict):
            raise ConfigError("state.supabase must be a YAML mapping.")
        blog_key = supabase.get("blog_key")
        if not isinstance(blog_key, str) or not blog_key.strip():
            raise ConfigError("state.supabase.blog_key must be a non-empty identifier.")
        table = supabase.get("table", "autoblog_state")
        if not isinstance(table, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table):
            raise ConfigError("state.supabase.table must be a valid SQL identifier.")

    if not isinstance(cfg["quality"].get("reject_duplicate_titles", True), bool):
        raise ConfigError("quality.reject_duplicate_titles must be true or false.")
    # Retain the historical quality key as a compatibility fallback.
    _integer(content.get("min_headings", cfg["quality"].get("min_headings", min_headings)),
             "content.min_headings", 1, 30)
