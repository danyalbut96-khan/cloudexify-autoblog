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
            f"Configuration not found: {config_path}. Copy {example} to {config_path} and edit it."
        )
    try:
        data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ConfigError(f"Invalid YAML in {config_path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError("The configuration root must be a YAML mapping.")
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
    if not content.get("categories"):
        raise ConfigError("content.categories must contain at least one category.")
    if content.get("default_category") not in content["categories"]:
        raise ConfigError("content.default_category must exist in content.categories.")
    low, high = int(content.get("min_words", 0)), int(content.get("max_words", 0))
    if low < 100 or high < low:
        raise ConfigError("content word limits are invalid (min_words >= 100 and max_words >= min_words).")
    if llm.get("provider", "gemini") != "gemini":
        raise ConfigError("The MVP currently supports the Gemini provider. Other providers are planned.")
    if cfg["publishing"].get("platform") != "blogger":
        raise ConfigError("The MVP currently supports Blogger publishing.")
    cfg.setdefault("research", {})
    cfg.setdefault("images", {"mode": "none", "max_images": 0})
    cfg.setdefault("quality", {})


def env_required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ConfigError(f"Required environment variable is not set: {name}")
    return value
