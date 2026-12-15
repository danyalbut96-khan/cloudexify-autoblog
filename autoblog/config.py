from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml


class ConfigError(ValueError):
    """Raised when project configuration is missing or invalid."""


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
    model_override = os.getenv("GEMINI_MODEL", "").strip()
    if model_override:
        llm = data.setdefault("llm", {})
        if isinstance(llm, dict):
            llm["model"] = model_override
    validate_config(data)
    return data


def validate_config(cfg: dict[str, Any]) -> None:
    required = ("app", "content", "llm", "publishing", "quality")
    missing = [key for key in required if not isinstance(cfg.get(key), dict)]
    if missing:
        raise ConfigError(f"Missing configuration sections: {', '.join(missing)}")

    app, content, llm = cfg["app"], cfg["content"], cfg["llm"]
    for key in ("name", "language", "audience", "niche", "timezone", "publish_mode"):
        if not str(app.get(key, "")).strip():
            raise ConfigError(f"app.{key} must be set.")
    if app["publish_mode"] not in {"draft", "live"}:
        raise ConfigError("app.publish_mode must be 'draft' or 'live'.")
    categories = content.get("categories")
    if not isinstance(categories, list) or not categories or not all(isinstance(x, str) and x.strip() for x in categories):
        raise ConfigError("content.categories must be a non-empty list of category names.")
    if content.get("default_category") not in categories:
        raise ConfigError("content.default_category must exist in content.categories.")
    low, high = int(content.get("min_words", 0)), int(content.get("max_words", 0))
    if low < 100 or high < low:
        raise ConfigError("content word limits are invalid (min_words >= 100 and max_words >= min_words).")
    if llm.get("provider", "gemini") != "gemini":
        raise ConfigError("The current release supports Gemini. Additional providers are planned.")
    if cfg["publishing"].get("platform") != "blogger":
        raise ConfigError("The current release supports Blogger publishing.")
    research = cfg.setdefault("research", {})
    if not isinstance(research, dict):
        raise ConfigError("research must be a YAML mapping.")
    images = cfg.setdefault("images", {"mode": "none"})
    if not isinstance(images, dict) or images.get("mode", "none") not in {"none", "cloudflare"}:
        raise ConfigError("images.mode must be 'none' or 'cloudflare'.")
    cfg.setdefault("quality", {})
