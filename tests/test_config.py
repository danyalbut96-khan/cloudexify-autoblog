import pytest

from autoblog.config import ConfigError, validate_config


def valid_config():
    return {
        "app": {"name": "Demo", "language": "English", "audience": "Readers",
                "niche": "Technology", "timezone": "UTC", "publish_mode": "draft"},
        "content": {"categories": ["Guides"], "default_category": "Guides",
                    "min_words": 100, "max_words": 500},
        "llm": {"provider": "gemini"},
        "publishing": {"platform": "blogger"},
        "quality": {},
    }


def test_valid_config_passes():
    validate_config(valid_config())


def test_unknown_provider_fails():
    cfg = valid_config()
    cfg["llm"]["provider"] = "other"
    with pytest.raises(ConfigError):
        validate_config(cfg)


def test_category_must_be_configured():
    cfg = valid_config()
    cfg["content"]["default_category"] = "Missing"
    with pytest.raises(ConfigError):
        validate_config(cfg)
