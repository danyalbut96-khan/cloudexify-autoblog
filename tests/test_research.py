from types import SimpleNamespace

from autoblog.research import rss


class _Response:
    def __init__(self, content):
        self.content = content

    @staticmethod
    def raise_for_status():
        return None


class _Session:
    @staticmethod
    def get(url, **kwargs):
        return _Response(url.encode("utf-8"))


def test_collect_honors_candidate_limit_and_feed_weight(monkeypatch):
    low_entries = [
        SimpleNamespace(title="Lower priority", link="https://example.com/one",
                        summary="First", published_parsed=None, updated_parsed=None),
    ]
    high_entries = [
        SimpleNamespace(title="Higher priority", link="https://example.com/two",
                        summary="Second", published_parsed=None, updated_parsed=None),
    ]
    monkeypatch.setattr(rss, "_session", lambda: _Session())
    monkeypatch.setattr(
        rss.feedparser, "parse",
        lambda content: SimpleNamespace(entries=high_entries if b"/high" in content else low_entries),
    )

    results = rss.collect([
        {"name": "Low", "url": "https://feeds.example/low", "weight": 1},
        {"name": "High", "url": "https://feeds.example/high", "weight": 5},
    ], max_candidates=1)

    assert len(results) == 1
    assert results[0].title == "Higher priority"
