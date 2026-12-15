import pytest

from autoblog.config import ConfigError, load_config, validate_config


def valid_config():
    return {
        "app": {"name": "Demo", "language": "English", "audience": "Readers",
                "niche": "Technology", "timezone": "UTC", "publish_mode": "draft"},
        "content": {"categories": ["Guides"], "default_category": "Guides",
                    "min_words": 100, "max_words": 500},
        "llm": {"provider": "gemini", "model": "gemini-3.5-flash-lite"},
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


def test_invalid_word_limits_raise_config_error():
    cfg = valid_config()
    cfg["content"]["min_words"] = "not-a-number"
    with pytest.raises(ConfigError, match="content.min_words"):
        validate_config(cfg)


def test_max_words_must_not_be_lower_than_min_words():
    cfg = valid_config()
    cfg["content"]["min_words"] = 900
    cfg["content"]["max_words"] = 800
    with pytest.raises(ConfigError, match="greater than or equal"):
        validate_config(cfg)


def test_feed_urls_must_use_https():
    cfg = valid_config()
    cfg["research"] = {"feeds": [{"name": "Unsafe", "url": "http://example.com/feed"}]}
    with pytest.raises(ConfigError, match="valid HTTPS URL"):
        validate_config(cfg)


def test_cloudflare_image_mode_requires_a_model():
    cfg = valid_config()
    cfg["images"] = {"mode": "cloudflare", "model": ""}
    with pytest.raises(ConfigError, match="images.model"):
        validate_config(cfg)


def test_temperature_must_be_in_supported_range():
    cfg = valid_config()
    cfg["llm"]["temperature"] = 3
    with pytest.raises(ConfigError, match="temperature"):
        validate_config(cfg)



def test_anthropic_primary_provider_is_supported():
    cfg = valid_config()
    cfg["llm"]["provider"] = "anthropic"
    validate_config(cfg)


def test_fallback_must_use_a_different_supported_provider():
    cfg = valid_config()
    cfg["llm"]["fallback"] = {"enabled": True, "provider": "gemini", "model": "gemini-backup"}
    with pytest.raises(ConfigError, match="different supported provider"):
        validate_config(cfg)


def test_enabled_fallback_requires_a_model():
    cfg = valid_config()
    cfg["llm"]["fallback"] = {"enabled": True, "provider": "anthropic", "model": ""}
    with pytest.raises(ConfigError, match="fallback.model"):
        validate_config(cfg)


def test_anthropic_model_override_only_applies_to_anthropic_primary(tmp_path, monkeypatch):
    import yaml

    cfg = valid_config()
    cfg["llm"]["provider"] = "anthropic"
    cfg["llm"]["model"] = "claude-default"
    config_path = tmp_path / "settings.yml"
    config_path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-override")
    monkeypatch.setenv("ANTHROPIC_MODEL", "claude-override")

    loaded = load_config(config_path)

    assert loaded["llm"]["model"] == "claude-override"


def test_wikimedia_image_mode_is_supported():
    cfg = valid_config()
    cfg["images"] = {"mode": "wikimedia", "insert_in_article": True}
    validate_config(cfg)


def test_wordpress_platform_requires_category_ids_for_every_allowed_category():
    cfg = valid_config()
    cfg["content"]["categories"] = ["Guides", "News"]
    cfg["publishing"] = {
        "platform": "wordpress",
        "wordpress": {"category_ids": {"Guides": 3}},
    }
    with pytest.raises(ConfigError, match="Missing WordPress category IDs"):
        validate_config(cfg)


def test_wordpress_platform_accepts_complete_category_mapping():
    cfg = valid_config()
    cfg["content"]["categories"] = ["Guides", "News"]
    cfg["publishing"] = {
        "platform": "wordpress",
        "wordpress": {"category_ids": {"Guides": 3, "News": 5}},
    }
    validate_config(cfg)


def test_supabase_state_backend_requires_a_blog_key():
    cfg = valid_config()
    cfg["state"] = {"backend": "supabase", "supabase": {"blog_key": ""}}
    with pytest.raises(ConfigError, match="blog_key"):
        validate_config(cfg)


def test_supabase_state_backend_accepts_blog_key_and_table():
    cfg = valid_config()
    cfg["state"] = {"backend": "supabase", "supabase": {"blog_key": "finance", "table": "autoblog_state"}}
    validate_config(cfg)
