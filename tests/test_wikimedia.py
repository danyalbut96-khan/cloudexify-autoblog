from types import SimpleNamespace

import pytest

from autoblog.images.wikimedia import CommonsError, WikimediaCommonsProvider


class _Response:
    def __init__(self, pages):
        self.pages = pages

    @staticmethod
    def raise_for_status():
        return None

    def json(self):
        return {"query": {"pages": self.pages}}


class _Session:
    def __init__(self, pages):
        self.pages = pages
        self.last_params = None

    def get(self, url, params, **kwargs):
        self.last_params = params
        return _Response(self.pages)


def _page(title, license_name, license_url, mime="image/jpeg"):
    metadata = {
        "LicenseShortName": {"value": license_name},
        "LicenseUrl": {"value": license_url},
        "Artist": {"value": "<a href='https://artist.example'>Jane Doe</a>"},
        "ObjectName": {"value": "Editorial photograph"},
    }
    return {"title": title, "imageinfo": [{
        "mime": mime,
        "thumburl": "https://upload.wikimedia.org/thumb.jpg",
        "extmetadata": metadata,
    }]}


def test_commons_search_returns_openly_licensed_image_and_attribution():
    session = _Session([
        _page("File:Commercial restriction.jpg", "CC BY-NC 4.0", "https://creativecommons.org/licenses/by-nc/4.0/"),
        _page("File:Open image.jpg", "CC BY-SA 4.0", "https://creativecommons.org/licenses/by-sa/4.0/"),
    ])
    image = WikimediaCommonsProvider(session=session).search("technology")

    assert image.image_url == "https://upload.wikimedia.org/thumb.jpg"
    assert image.artist == "Jane Doe"
    assert image.license_name == "CC BY-SA 4.0"
    assert image.page_url.startswith("https://commons.wikimedia.org/wiki/File:")
    assert session.last_params["gsrnamespace"] == 6


def test_commons_public_domain_uses_file_page_as_license_reference():
    session = _Session([_page("File:Public domain.jpg", "Public domain", "")])
    image = WikimediaCommonsProvider(session=session).search("history")
    assert image.license_url == image.page_url


def test_commons_search_rejects_noncommercial_and_unsupported_images():
    session = _Session([
        _page("File:NC.jpg", "CC BY-NC 4.0", "https://creativecommons.org/licenses/by-nc/4.0/"),
        _page("File:Vector.svg", "CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/", "image/svg+xml"),
    ])
    with pytest.raises(CommonsError, match="No suitable"):
        WikimediaCommonsProvider(session=session).search("test")
