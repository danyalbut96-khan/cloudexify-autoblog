# Discord notifications

Discord notifications are optional and work in both local and GitHub Actions execution modes.

## Create a webhook

1. Open your Discord server and choose the channel for automation alerts.
2. Open **Edit Channel → Integrations → Webhooks**.
3. Create a webhook and copy its URL.
4. Set `DISCORD_WEBHOOK_URL` in local `.env` or GitHub Actions Secrets.
5. Run a dry-run to verify a completion notification.

The notifier posts a short status, article title, preview or published URL, and an error summary if a run fails. It disables user mentions in webhook messages.

Treat the webhook URL as a secret. Anyone who obtains it may be able to post to that channel. Regenerate it if exposed.

The optional Discord slash-command control Worker is a separate deployment and is not required for basic notifications.


## Optional slash-command control Worker

The repository also includes a Cloudflare Worker under `discord-worker/` for:

- `/autoblog status` — latest GitHub Actions run.
- `/autoblog run topic:<topic>` — queue a dry-run preview.
- `/autoblog publish topic:<topic>` — queue a run using the repository's configured draft/live mode.

Only Discord administrators or members with Manage Server permission can queue jobs. The Worker validates Discord's Ed25519 request signatures, limits commands to a configured server/channel, and deduplicates repeated interactions using Cloudflare KV.

Follow [discord-worker/README.md](../discord-worker/README.md) for deployment. This control Worker is optional; webhook notifications work without it.
