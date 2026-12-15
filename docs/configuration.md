# Configuration

Run `autoblog init` to create a starter configuration and a local `.env` file. Edit `config/settings.yml` for your publication.

## Main sections

- `app`: publication name, audience, niche, language, timezone and publish mode.
- `content`: category allow-list, article length, headings, tone and editorial instructions.
- `research`: RSS/Atom feed list, maximum age, candidate limit and request timeout.
- `llm`: Gemini provider, model, output token cap and temperature.
- `publishing`: currently Blogger.
- `images`: `none` or `cloudflare`; Cloudflare image generation is optional.
- `quality`: duplicate-title and HTML/content validation policy.

## Supported values

- `app.publish_mode`: `draft` or `live`.
- `llm.provider`: `gemini`.
- `publishing.platform`: `blogger`.
- `images.mode`: `none` or `cloudflare`.

The application rejects unsupported providers and publishing platforms instead of silently ignoring them.

## Environment variables

Secrets are loaded from the local `.env` file or injected by GitHub Actions:

- `GEMINI_API_KEY` — required for generation.
- `BLOGGER_BLOG_ID`, `BLOGGER_CLIENT_ID`, `BLOGGER_CLIENT_SECRET`, `BLOGGER_REFRESH_TOKEN` — required for Blogger publishing.
- `DISCORD_WEBHOOK_URL` — optional notifications.
- `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`, `CF_IMAGE_MODEL` — optional image generation.
- `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET_NAME`, `R2_PUBLIC_BASE_URL` — R2 storage for live image publishing.

## Safe publishing

Keep `app.publish_mode: draft` initially. Run `autoblog run --topic "..." --dry-run`, inspect the HTML and image output, then test a Blogger draft. Switch to `live` only after reviewing the draft.

GitHub Actions manual runs default to dry-run. Scheduled runs follow the configured publish mode.
