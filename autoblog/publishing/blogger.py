from __future__ import annotations

import os
import time
from urllib.parse import urlparse

import requests


class BloggerError(RuntimeError):
    pass


class BloggerPublisher:
    TOKEN_URL = "https://oauth2.googleapis.com/token"
    API = "https://www.googleapis.com/blogger/v3"

    def __init__(self):
        self.blog_id = self._required("BLOGGER_BLOG_ID")
        self.client_id = self._required("BLOGGER_CLIENT_ID")
        self.client_secret = self._required("BLOGGER_CLIENT_SECRET")
        self.refresh_token = self._required("BLOGGER_REFRESH_TOKEN")
        self.access_token: str | None = None

    @staticmethod
    def _required(key: str) -> str:
        value = os.getenv(key, "").strip()
        if not value:
            raise BloggerError(f"Missing environment variable: {key}")
        return value

    def _token(self) -> str:
        response = requests.post(self.TOKEN_URL, data={
            "client_id": self.client_id, "client_secret": self.client_secret,
            "refresh_token": self.refresh_token, "grant_type": "refresh_token",
        }, timeout=30)
        if response.status_code != 200:
            raise BloggerError(f"Google OAuth failed ({response.status_code}): {response.text[:200]}")
        self.access_token = response.json()["access_token"]
        return self.access_token

    def _request(self, method: str, path: str, **kwargs):
        token = self.access_token or self._token()
        response = requests.request(method, self.API + path,
                                    headers={"Authorization": f"Bearer {token}"},
                                    timeout=45, **kwargs)
        if response.status_code == 401:
            self.access_token = self._token()
            response = requests.request(method, self.API + path,
                                        headers={"Authorization": f"Bearer {self.access_token}"},
                                        timeout=45, **kwargs)
        if response.status_code >= 400:
            raise BloggerError(f"Blogger API failed ({response.status_code}): {response.text[:240]}")
        return response.json()

    def find_title(self, title: str) -> dict | None:
        page_token = None
        target = " ".join(title.casefold().split())
        for _ in range(5):
            params = {"fetchBodies": "false", "maxResults": 100}
            if page_token:
                params["pageToken"] = page_token
            data = self._request("GET", f"/blogs/{self.blog_id}/posts", params=params)
            for item in data.get("items", []):
                if " ".join(str(item.get("title", "")).casefold().split()) == target:
                    return item
            page_token = data.get("nextPageToken")
            if not page_token:
                break
        return None

    def publish(self, article: dict, draft: bool = True) -> dict:
        existing = self.find_title(article["title"])
        if existing:
            return {"status": "already_exists", "post": existing}
        body = {
            "kind": "blogger#post",
            "title": article["title"],
            "content": article["body_html"],
            "labels": [article["category"], *article.get("tags", [])],
        }
        # Do not automatically retry this write: the remote service may have accepted it
        # even if the response was lost. The next run performs title reconciliation first.
        data = self._request("POST", f"/blogs/{self.blog_id}/posts",
                             params={"isDraft": str(draft).lower()}, json=body)
        post_id = data.get("id")
        if not post_id:
            raise BloggerError("Blogger insert returned no post ID; inspect Blogger before retrying.")
        verified = self._request("GET", f"/blogs/{self.blog_id}/posts/{post_id}")
        url = verified.get("url", "")
        parsed = urlparse(url)
        if not (parsed.scheme == "https" and parsed.netloc and parsed.path not in ("", "/")):
            raise BloggerError("Blogger post created but its article permalink could not be verified.")
        return {"status": "draft" if draft else "live", "post": verified}
