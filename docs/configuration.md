# Configuration

Run `autoblog init` for an interactive first-time setup. The wizard writes `config/settings.yml` and can securely collect the API key for the selected primary provider and optional fallback into `.env`. For unattended setup, use `autoblog init --defaults`.

## What users can edit

- `app`: publication name, audience, niche, language, timezone and publish mode.
- `content`: category allow-list, article type, minimum/maximum article length, headings, tone and editorial instructions.
- `research`: RSS/Atom feed list, maximum age, candidate limit and request timeout.
- `llm`: Gemini or Anthropic primary provider, model, optional fallback provider/model, output token cap and temperature.
- `publishing`: Blogger or WordPress; WordPress requires a category-name-to-ID mapping.\n- `state`: local JSON (default) or Supabase durable history with a per-publication blog key.
- `images`: `none`, `cloudflare` or `wikimedia`; Cloudflare generation is optional and Wikimedia Commons adds visible licensing attribution.
- `quality`: duplicate-title and HTML/content validation policy.

## Supported values

- `app.publish_mode`: `draft` or `live`.
- `llm.provider`: `gemini` or `anthropic`.
- `llm.fallback.enabled`: `true` or `false`; when enabled, configure a different provider and its model.
- `publishing.platform`: `blogger` or `wordpress`.
- `publishing.wordpress.category_ids`: required mapping for every configured content category when WordPress is selected.
- `images.mode`: `none`, `cloudflare` or `wikimedia`.

The application rejects unsupported providers and publishing platforms instead of silently ignoring them. Keep draft mode until Blogger publishing has been tested.

## Environment variables

Secrets are loaded from the local `.env` file or injected by GitHub Actions:

- `GEMINI_API_KEY` — required when Gemini is selected as primary or fallback.
- `GEMINI_MODEL` — optional Gemini model override when Gemini is the primary provider.
- `ANTHROPIC_API_KEY` — required when Anthropic is used.
- `ANTHROPIC_MODEL` — optional Anthropic model override when Anthropic is primary.
- `BLOGGER_BLOG_ID`, `BLOGGER_CLIENT_ID`, `BLOGGER_CLIENT_SECRET`, `BLOGGER_REFRESH_TOKEN` — required for Blogger publishing.
- `WORDPRESS_SITE_URL`, `WORDPRESS_USERNAME`, `WORDPRESS_APP_PASSWORD` — required for WordPress publishing.
- `DISCORD_WEBHOOK_URL` — optional notifications.
- `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`, `CF_IMAGE_MODEL` — optional image generation.
- `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET_NAME`, `R2_PUBLIC_BASE_URL` — R2 storage for live image publishing.

Store secrets in `.env`, never in the YAML file or source control. The CLI attempts to restrict `.env` permissions to the current user.

## Safe publishing

Keep `app.publish_mode: draft` initially. Run `autoblog run --topic "..." --dry-run`, inspect the HTML and image output, then test a Blogger draft. Switch to `live` only after reviewing the draft.

GitHub Actions manual runs default to dry-run. Scheduled runs follow the configured publish mode.
