import pytest

from autoblog.content import generator
from autoblog.providers.base import ProviderError


def config():
    return {
        "app": {"name": "Demo", "niche": "Technology", "audience": "Readers",
                "language": "English", "timezone": "UTC"},
        "content": {"tone": "Clear", "article_type": "evergreen", "categories": ["Guides"],
                    "default_category": "Guides", "min_words": 700, "max_words": 1000,
                    "min_headings": 2, "system_instructions": "No fabricated facts."},
        "llm": {"provider": "gemini", "model": "gemini-test",
                "fallback": {"enabled": True, "provider": "anthropic", "model": "claude-test"}},
    }


def test_anthropic_fallback_runs_after_primary_provider_error(monkeypatch):
    calls = []

    def fake_provider(provider, model, prompt, max_output_tokens, temperature):
        calls.append((provider, model))
        if provider == "gemini":
            raise ProviderError("primary unavailable")
        return {"title": "Recovered", "body_html": "<p>ok</p>"}

    monkeypatch.setattr(generator, "_generate_with_provider", fake_provider)
    result = generator.generate(config(), "A test topic")

    assert result["title"] == "Recovered"
    assert calls == [("gemini", "gemini-test"), ("anthropic", "claude-test")]


def test_disabled_fallback_does_not_call_secondary_provider(monkeypatch):
    cfg = config()
    cfg["llm"]["fallback"]["enabled"] = False
    calls = []

    def fake_provider(provider, model, prompt, max_output_tokens, temperature):
        calls.append(provider)
        raise ProviderError("primary unavailable")

    monkeypatch.setattr(generator, "_generate_with_provider", fake_provider)
    with pytest.raises(ProviderError, match="primary unavailable"):
        generator.generate(cfg, "A test topic")
    assert calls == ["gemini"]


def test_both_provider_failures_are_reported(monkeypatch):
    def fake_provider(provider, model, prompt, max_output_tokens, temperature):
        raise ProviderError(provider + " unavailable")

    monkeypatch.setattr(generator, "_generate_with_provider", fake_provider)
    with pytest.raises(ProviderError, match="fallback provider 'anthropic' also failed"):
        generator.generate(config(), "A test topic")
