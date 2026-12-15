from pathlib import Path

from autoblog.cli import main


def test_init_creates_config_and_env(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    config = tmp_path / "config" / "settings.yml"
    assert main(["init", "--config", str(config)]) == 0
    assert config.exists()
    assert (tmp_path / ".env").exists()
    assert "GEMINI_API_KEY" in (tmp_path / ".env").read_text()


def test_init_does_not_overwrite_existing_config(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    config = tmp_path / "settings.yml"
    config.write_text("custom: true", encoding="utf-8")
    assert main(["init", "--config", str(config)]) == 2
    assert config.read_text(encoding="utf-8") == "custom: true"
