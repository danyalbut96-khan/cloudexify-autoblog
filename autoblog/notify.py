from __future__ import annotations

import os
from typing import Any

import requests


class NotificationError(RuntimeError):
    pass


class DiscordNotifier:
    """Optional Discord webhook notifier. A missing webhook disables notifications."""

    def __init__(self, webhook_url: str | None = None):
        self.webhook_url = (webhook_url or os.getenv("DISCORD_WEBHOOK_URL", "")).strip()

    @property
    def enabled(self) -> bool:
        return bool(self.webhook_url)

    def send(self, title: str, status: str, details: dict[str, Any] | None = None) -> None:
        if not self.enabled:
            return
        details = details or {}
        lines = [f"**AutoBlog · {status.upper()}**", title[:250]]
        if details.get("url"):
            lines.append(str(details["url"])[:500])
        if details.get("preview"):
            lines.append(f"Preview: `{details['preview']}`")
        if details.get("error"):
            lines.append(f"Error: {str(details['error'])[:700]}")
        payload = {"content": "\n".join(lines)[:1900], "allowed_mentions": {"parse": []}}
        response = requests.post(self.webhook_url, json=payload, timeout=15)
        if response.status_code not in (200, 204):
            raise NotificationError(f"Discord webhook returned HTTP {response.status_code}.")
