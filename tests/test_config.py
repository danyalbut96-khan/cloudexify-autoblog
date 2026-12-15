import pytest

from autoblog.config import ConfigError, load_config, validate_config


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


def test_gemini_model_environment_override(tmp_path, monkeypatch):
    import yaml

    config_path = tmp_path / "settings.yml"
    config_path.write_text(yaml.safe_dump(valid_config()), encoding="utf-8")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    loaded = load_config(config_path)
    assert loaded["llm"]["model"] == "gemini-3.5-flash-lite"
