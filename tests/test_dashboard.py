import yaml
from fastapi.testclient import TestClient

from autoblog.dashboard import create_app, discover_profiles


def _config(name="Demo Publication", publish_mode="draft", state_path="data/state.json"):
    return {
        "app": {"name": name, "niche": "Technology", "audience": "Readers",
                "language": "English", "timezone": "UTC", "publish_mode": publish_mode},
        "content": {"categories": ["Guides"], "default_category": "Guides", "min_words": 700,
                    "max_words": 1200, "min_headings": 2, "tone": "Clear",
                    "article_type": "evergreen", "system_instructions": ""},
        "llm": {"provider": "gemini", "model": "gemini-3.5-flash-lite"},
        "publishing": {"platform": "blogger"},
        "quality": {"reject_duplicate_titles": True},
        "images": {"mode": "none"},
        "state": {"backend": "local", "path": state_path},
    }


def _write_config(path, config):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(config), encoding="utf-8")


def test_dashboard_requires_login_and_lists_multiple_profiles(tmp_path):
    config_root = tmp_path / "config"
    _write_config(config_root / "settings.yml", _config())
    _write_config(config_root / "profiles" / "finance.yml", _config("Finance Journal"))
    assert [p["id"] for p in discover_profiles(config_root)] == ["default", "finance"]

    client = TestClient(create_app("dashboard-secret", config_root))
    assert client.get("/api/profiles").status_code == 401
    assert client.post("/api/login", json={"token": "wrong"}).status_code == 401
    assert client.post("/api/login", json={"token": "dashboard-secret"}).status_code == 200
    profiles = client.get("/api/profiles").json()["profiles"]
    assert [p["name"] for p in profiles] == ["Demo Publication", "Finance Journal"]


def test_dashboard_queues_preview_for_selected_profile(tmp_path, monkeypatch):
    config_root = tmp_path / "config"
    _write_config(config_root / "settings.yml", _config(state_path=str(tmp_path / "state.json")))
    monkeypatch.setattr(
        "autoblog.pipeline.run",
        lambda cfg, topic, dry_run: {"status": "dry_run", "title": topic, "preview": "out/demo.html"},
    )
    client = TestClient(create_app("token", config_root))
    client.post("/api/login", json={"token": "token"})
    response = client.post("/api/profiles/default/run", json={"topic": "Dashboard test", "dry_run": True})
    assert response.status_code == 200
    job = client.get("/api/jobs/" + response.json()["job_id"]).json()
    assert job["status"] == "completed"
    assert job["result"]["title"] == "Dashboard test"


def test_dashboard_requires_explicit_confirmation_for_live_publish(tmp_path, monkeypatch):
    config_root = tmp_path / "config"
    _write_config(config_root / "settings.yml", _config(publish_mode="live"))
    monkeypatch.setattr("autoblog.pipeline.run", lambda cfg, topic, dry_run: {"status": "published", "title": topic})
    client = TestClient(create_app("token", config_root))
    client.post("/api/login", json={"token": "token"})
    denied = client.post("/api/profiles/default/run", json={"topic": "Live test", "dry_run": False})
    assert denied.status_code == 400
    accepted = client.post("/api/profiles/default/run", json={
        "topic": "Live test", "dry_run": False, "confirm_live": "PUBLISH LIVE",
    })
    assert accepted.status_code == 200
