import pytest

from autoblog.publishing.wordpress import WordPressError, WordPressPublisher


class _Response:
    def __init__(self, payload, status=200):
        self.payload = payload
        self.status_code = status

    def raise_for_status(self):
        if self.status_code >= 400:
            import requests
            raise requests.HTTPError("request failed")

    def json(self):
        return self.payload


class _Session:
    def __init__(self, existing=None):
        self.existing = existing or []
        self.post_payload = None
        self.post_calls = 0

    def get(self, url, **kwargs):
        return _Response(self.existing)

    def post(self, url, json, **kwargs):
        self.post_calls += 1
        self.post_payload = json
        return _Response({"id": 42, "link": "https://site.example/hello-world/"}, 201)


def _publisher(monkeypatch, session):
    monkeypatch.setenv("WORDPRESS_SITE_URL", "https://site.example")
    monkeypatch.setenv("WORDPRESS_USERNAME", "editor")
    monkeypatch.setenv("WORDPRESS_APP_PASSWORD", "abcd efgh")
    return WordPressPublisher(category_ids={"Guides": 3}, tag_ids={"python": 8}, session=session)


def test_wordpress_publishes_draft_with_mapped_categories_and_tags(monkeypatch):
    session = _Session()
    publisher = _publisher(monkeypatch, session)
    result = publisher.publish({
        "title": "Hello World",
        "description": "A short summary",
        "body_html": "<p>Content</p>",
        "category": "Guides",
        "tags": ["Python", "unmapped"],
    }, draft=True)

    assert result == {"status": "draft", "post": {"id": 42, "url": "https://site.example/hello-world/"}}
    assert session.post_payload["status"] == "draft"
    assert session.post_payload["categories"] == [3]
    assert session.post_payload["tags"] == [8]


def test_wordpress_live_publish_uses_publish_status(monkeypatch):
    session = _Session()
    publisher = _publisher(monkeypatch, session)
    result = publisher.publish({
        "title": "Hello World", "description": "Summary", "body_html": "<p>Content</p>",
        "category": "Guides", "tags": [],
    }, draft=False)
    assert result["status"] == "published"
    assert session.post_payload["status"] == "publish"


def test_wordpress_does_not_duplicate_existing_slug(monkeypatch):
    session = _Session(existing=[{"id": 12, "link": "https://site.example/existing/"}])
    publisher = _publisher(monkeypatch, session)
    result = publisher.publish({
        "title": "Hello World", "description": "Summary", "body_html": "<p>Content</p>",
        "category": "Guides", "tags": [],
    })
    assert result["status"] == "already_exists"
    assert session.post_calls == 0


def test_wordpress_requires_category_mapping(monkeypatch):
    session = _Session()
    publisher = _publisher(monkeypatch, session)
    with pytest.raises(WordPressError, match="No WordPress category ID"):
        publisher.publish({
            "title": "Hello World", "description": "Summary", "body_html": "<p>Content</p>",
            "category": "News", "tags": [],
        })


def test_wordpress_requires_https_site_url(monkeypatch):
    monkeypatch.setenv("WORDPRESS_SITE_URL", "http://site.example")
    monkeypatch.setenv("WORDPRESS_USERNAME", "editor")
    monkeypatch.setenv("WORDPRESS_APP_PASSWORD", "secret")
    with pytest.raises(WordPressError, match="HTTPS"):
        WordPressPublisher(category_ids={"Guides": 3})
