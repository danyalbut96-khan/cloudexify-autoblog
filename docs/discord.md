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
