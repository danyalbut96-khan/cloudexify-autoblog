import pytest

from autoblog.images.r2 import R2StorageError, image_extension
from autoblog.notify import DiscordNotifier, NotificationError
from autoblog.quality import validate_article


def test_discord_webhook_rejects_non_discord_host():
    notifier = DiscordNotifier("https://example.com/api/webhooks/123/token")
    with pytest.raises(NotificationError):
        notifier.send("Title", "success")


def test_discord_webhook_is_optional():
    assert DiscordNotifier("").enabled is False


def test_r2_detects_png_signature():
    assert image_extension(b"\x89PNG\r\n\x1a\n" + b"x" * 30) == ("image/png", "png")


def test_r2_rejects_unknown_image_format():
    with pytest.raises(R2StorageError):
        image_extension(b"not an image")


def test_quality_allows_safe_preview_image():
    cfg = {"content": {"categories": ["Guides"], "min_words": 100,
                       "max_words": 500, "min_headings": 1},
           "quality": {}}
    body = '<h2>Overview</h2><p><img src="cover.png" alt="Cover" loading="lazy"></p>' + "<p>" + ("Useful information " * 60) + "</p>"
    article = {"title": "A useful guide", "description": "Description",
               "category": "Guides", "body_html": body}
    assert validate_article(article, cfg) == []


def test_quality_rejects_http_image_url():
    cfg = {"content": {"categories": ["Guides"], "min_words": 100,
                       "max_words": 500, "min_headings": 1},
           "quality": {}}
    body = '<h2>Overview</h2><img src="http://example.com/cover.jpg" alt="Cover">' + "<p>" + ("Useful information " * 60) + "</p>"
    article = {"title": "A useful guide", "description": "Description",
               "category": "Guides", "body_html": body}
    assert any("Image URLs must use HTTPS" in error for error in validate_article(article, cfg))
