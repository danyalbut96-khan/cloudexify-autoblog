# API keys and GitHub Actions secrets

For local execution, put values in the ignored `.env` file created by `autoblog init`. For GitHub Actions, open **Settings → Secrets and variables → Actions**.

Never paste real keys into source files, issues, pull requests, screenshots or workflow logs.

## Required for generation

| GitHub Secret | Purpose |
|---|---|
| `GEMINI_API_KEY` | Gemini API access when Gemini is selected |
| `ANTHROPIC_API_KEY` | Anthropic API access when Anthropic is selected or configured as fallback |

Create a key in [Google AI Studio](https://aistudio.google.com/) and store it as `GEMINI_API_KEY`. For Anthropic, create an API key in the Anthropic Console and store it as `ANTHROPIC_API_KEY`. The `GEMINI_MODEL` and `ANTHROPIC_MODEL` variables can optionally override the primary provider's YAML model; leave them blank to use the configured model.

## Required for Blogger publishing

| GitHub Secret | Purpose |
|---|---|
| `BLOGGER_BLOG_ID` | Destination Blogger blog ID |
| `BLOGGER_CLIENT_ID` | Google OAuth client ID |
| `BLOGGER_CLIENT_SECRET` | Google OAuth client secret |
| `BLOGGER_REFRESH_TOKEN` | OAuth refresh token with Blogger access |

Enable Blogger API v3 in [Google Cloud Console](https://console.cloud.google.com/), configure OAuth consent, create an OAuth client, request scope `https://www.googleapis.com/auth/blogger`, and obtain a refresh token for the account that can edit the destination blog.

## Optional local dashboard

- `AUTOBLOG_DASHBOARD_TOKEN` — optional persistent login token for the local dashboard. If blank, a random token is generated and printed at startup.

Keep the dashboard bound to localhost. See [dashboard security guidance](dashboard.md).

## Optional Supabase state backend

| GitHub Setting | Type | Purpose |
|---|---|---|
| `SUPABASE_URL` | Variable | Supabase project HTTPS URL |
| `SUPABASE_SERVICE_ROLE_KEY` | Secret | Server-side database access |

Enable `state.backend: supabase` and run the supplied SQL schema. Never expose the service-role key in browser code. See [Supabase durable state](supabase-state.md).

## Optional WordPress publishing

| GitHub Setting | Type | Purpose |
|---|---|---|
| `WORDPRESS_SITE_URL` | Variable | HTTPS WordPress site URL |
| `WORDPRESS_USERNAME` | Variable | Dedicated WordPress user |
| `WORDPRESS_APP_PASSWORD` | Secret | WordPress Application Password |

Create a dedicated Editor user and an Application Password. See [WordPress publishing](wordpress.md).

## Optional Discord notifications

| GitHub Secret | Purpose |
|---|---|
| `DISCORD_WEBHOOK_URL` | Webhook for success/failure notifications |

Create it in Discord under **Edit Channel → Integrations → Webhooks**. Treat the URL as a password.

## Optional Cloudflare Workers AI

| GitHub Setting | Type | Purpose |
|---|---|---|
| `CLOUDFLARE_ACCOUNT_ID` | Variable | Cloudflare account identifier |
| `CLOUDFLARE_API_TOKEN` | Secret | Workers AI inference token |
| `CF_IMAGE_MODEL` | Variable | Optional model override |

## Optional Cloudflare R2

| GitHub Setting | Type | Purpose |
|---|---|---|
| `R2_ACCESS_KEY_ID` | Secret | S3-compatible access key |
| `R2_SECRET_ACCESS_KEY` | Secret | S3-compatible secret |
| `R2_BUCKET_NAME` | Variable | Bucket name |
| `R2_PUBLIC_BASE_URL` | Variable | HTTPS public bucket/custom-domain base URL |

Use a bucket-scoped R2 token with object read/write permissions. Follow [Cloudflare setup](cloudflare.md).

## Variables versus secrets

Credentials, API keys, OAuth refresh tokens, webhook URLs and access keys belong in **Secrets**. Account IDs, model identifiers, bucket names and public base URLs are non-sensitive and belong in **Variables**.

The core pipeline does not require Discord or Cloudflare. Do not configure optional credentials unless you enable those integrations.
