from autoblog.cli import main


def test_init_creates_config_and_env(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    config = tmp_path / "config" / "settings.yml"
    assert main(["init", "--config", str(config), "--defaults"]) == 0
    assert config.exists()
    assert (tmp_path / ".env").exists()
    assert "GEMINI_API_KEY" in (tmp_path / ".env").read_text()


def test_init_does_not_overwrite_existing_config(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    config = tmp_path / "settings.yml"
    config.write_text("custom: true", encoding="utf-8")
    assert main(["init", "--config", str(config), "--defaults"]) == 2
    assert config.read_text(encoding="utf-8") == "custom: true"


def test_init_defaults_produce_valid_yaml_and_safe_draft_mode(tmp_path, monkeypatch):
    import yaml

    monkeypatch.chdir(tmp_path)
    assert main(["init", "--defaults"]) == 0
    config = yaml.safe_load((tmp_path / "config/settings.yml").read_text(encoding="utf-8"))
    assert config["app"]["publish_mode"] == "draft"
    assert config["llm"]["model"] == "gemini-3.5-flash-lite"


def test_init_wizard_collects_publication_settings(tmp_path, monkeypatch):
    import yaml

    monkeypatch.chdir(tmp_path)
    answers = iter([
        "Example Journal", "Small business", "Business owners", "English", "America/New_York",
        "Professional and practical", "Guides", "Guides, News", "analysis", "900", "1600",
        "gemini", "gemini-3.5-flash-lite", "yes", "anthropic", "claude-haiku-4-5",
        "local", "cloudflare", "@cf/black-forest-labs/flux-2-dev", "blogger", "live", "LIVE",
    ])
    monkeypatch.setattr("sys.stdin.isatty", lambda: True)
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))
    monkeypatch.setattr("autoblog.cli._save_provider_key", lambda path, provider: None)
    assert main(["init"]) == 0
    config = yaml.safe_load((tmp_path / "config/settings.yml").read_text(encoding="utf-8"))
    assert config["app"]["name"] == "Example Journal"
    assert config["app"]["niche"] == "Small business"
    assert config["content"]["categories"] == ["Guides", "News"]
    assert config["content"]["article_type"] == "analysis"
    assert config["content"]["min_words"] == 900
    assert config["content"]["max_words"] == 1600
    assert config["llm"]["provider"] == "gemini"
    assert config["llm"]["model"] == "gemini-3.5-flash-lite"
    assert config["llm"]["fallback"]["enabled"] is True
    assert config["llm"]["fallback"]["provider"] == "anthropic"
    assert config["llm"]["fallback"]["model"] == "claude-haiku-4-5"
    assert config["images"]["mode"] == "cloudflare"
    assert config["images"]["model"] == "@cf/black-forest-labs/flux-2-dev"
    assert config["app"]["publish_mode"] == "live"


def test_wordpress_category_id_mapping_prompt(monkeypatch):
    answers = iter(["Guides=3, News=5"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))
    from autoblog.cli import _ask_id_mapping

    assert _ask_id_mapping("Category IDs", ["Guides", "News"], {}) == {"Guides": 3, "News": 5}
