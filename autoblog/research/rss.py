from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from urllib.parse import urlparse

import feedparser
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


@dataclass
class Candidate:
    title: str
    url: str
    source: str
    summary: str
    published: datetime | None
    weight: int = 1


def _session() -> requests.Session:
    session = requests.Session()
    retry = Retry(total=2, backoff_factor=0.5, status_forcelist=(429, 500, 502, 503, 504),
                  allowed_methods=frozenset({"GET"}))
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session


def collect(feeds: list[dict], max_age_hours: int = 72, timeout: int = 20,\n            max_candidates: int = 20) -> list[Candidate]:
    cutoff = datetime.now(UTC) - timedelta(hours=max_age_hours)
    found: list[Candidate] = []
    session = _session()
    for feed in feeds:
        url = str(feed.get("url", ""))
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.hostname:
            continue
        try:
            response = session.get(url, timeout=timeout, headers={"User-Agent": "Cloudexify-AutoBlog/0.1"})
            response.raise_for_status()
            parsed_feed = feedparser.parse(response.content)
        except requests.RequestException:
            continue
        for entry in parsed_feed.entries:
            title = str(getattr(entry, "title", "") or "").strip()
            link = str(getattr(entry, "link", "") or "").strip()
            link_parts = urlparse(link)
            if not title or link_parts.scheme != "https" or not link_parts.hostname:
                continue
            stamp = None
            parsed_time = getattr(entry, "published_parsed", None) or getattr(entry, "updated_parsed", None)
            if parsed_time:
                stamp = datetime(*parsed_time[:6], tzinfo=UTC)
                if stamp < cutoff or stamp > datetime.now(UTC) + timedelta(hours=2):
                    continue
            summary = str(getattr(entry, "summary", "") or "")[:2000]
            found.append(Candidate(title, link, str(feed.get("name") or link_parts.hostname),
                                   summary, stamp, int(feed.get("weight", 1))))
    found.sort(key=lambda item: (item.weight, item.published or datetime.min.replace(tzinfo=UTC)),
               reverse=True)
    return found[:max(1, int(max_candidates))]
