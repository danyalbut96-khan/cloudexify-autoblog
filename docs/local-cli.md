# Local terminal mode

The local CLI is a first-class execution mode. GitHub Actions is convenient for scheduled runs, but it is not required.

## Install

### Windows 10/11

Use the PowerShell installer described in [windows.md](windows.md).

### Linux distributions

Use the portable Bash installer described in [linux.md](linux.md).

### Manual Python installation

```bash
git clone https://github.com/danyalbut96-khan/cloudexify-autoblog.git
cd cloudexify-autoblog
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install .
```

For Windows PowerShell, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

## First-time setup wizard

Run:

```bash
autoblog init
```

The wizard asks for publication identity, language, timezone, tone, categories, article type, minimum/maximum word limits, primary AI provider/model, optional fallback provider/model, image mode/model (none, Cloudflare or Wikimedia Commons), publishing platform (Blogger or WordPress), state backend (local or Supabase), and draft/live publishing mode. Press Enter to keep the suggested value. Draft is the safe default; selecting live requires typing LIVE to confirm. The wizard can securely prompt for the Gemini API key without echoing it to the terminal.

It creates:

- `config/settings.yml` — your publication settings.
- `.env` — private API keys and integration credentials (owner-only permissions where supported).

Existing files are not overwritten. Use `autoblog init --force` only when you intentionally want to replace the publication configuration. Existing `.env` is always preserved.

For scripts and non-interactive servers, use:

```bash
autoblog init --defaults
```

This creates starter files without prompts. Add your key to `.env` manually.

## What can I edit?

| File / setting | What it controls | Who should edit it |
|---|---|---|
| `app.name`, `app.niche`, `app.audience` | Publication identity and target readers | Publication owner |
| `app.language`, `app.timezone` | Writing language and schedule context | Publication owner |
| `app.publish_mode` | `draft` or `live` publishing | Admin only; keep `draft` until tested |
| `content.categories`, `default_category` | Allowed labels and default category | Editor |
| `content.min_words`, `max_words` | Article length | Editor |
| `content.tone`, `system_instructions` | Writing style and editorial rules | Editor |
| `research.feeds` | RSS/Atom sources used for topic research | Research/editorial admin |
| `llm.model` | Gemini model identifier | Technical admin |
| `.env` values | API keys, OAuth tokens, webhooks and storage credentials | System admin only |

Never share or commit `.env`. The API key for the selected AI provider is required for generation. Configure both provider keys when automatic fallback is enabled; Blogger credentials are only required when publishing.

## Validate and preview

```bash
autoblog validate
autoblog run --topic "A topic relevant to my publication" --dry-run
```

The preview is saved under `out/`. Dry-run still calls the configured AI provider and may incur API usage; it only prevents publication.

## Commands

```bash
autoblog --help
autoblog --version
autoblog init
autoblog init --defaults
autoblog validate
autoblog run --topic "A topic relevant to my publication" --dry-run
autoblog run --topic "A topic relevant to my publication"
autoblog run --topic "A topic relevant to my publication" --live
autoblog run --no-notify
```

- `--dry-run`: generate a preview and local image artifacts without publishing.
- Normal `run`: obeys `app.publish_mode` (`draft` or `live`).
- `--live`: explicitly overrides the configured mode to public live publishing.
- `--no-notify`: suppresses Discord messages for that run.

Generated files are written under `out/`. Local publishing history is stored in `data/state.json`.

## Optional integrations

- Discord: set `DISCORD_WEBHOOK_URL` in `.env`.
- Cloudflare Workers AI: set `images.mode: cloudflare`, `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN`.
- Cloudflare R2: required for stable public image URLs in live posts. Install `python -m pip install "cloudexify-autoblog[cloudflare]"` and set the four R2 values in `.env`.

See [Discord](discord.md) and [Cloudflare](cloudflare.md).

## Scheduling

Use cron, a systemd timer or Windows Task Scheduler to invoke `autoblog run`. AutoBlog is a one-run process and does not install a persistent daemon. Configure the scheduler to avoid overlapping runs.


## Multiple publication profiles

Create one private configuration file per publication:

    autoblog init --config config/profiles/finance.yml
    autoblog init --config config/profiles/technology.yml

Validate or run a specific profile by passing the same path:

    autoblog validate --config config/profiles/finance.yml
    autoblog run --config config/profiles/finance.yml --topic "A finance topic" --dry-run

Set a unique state.path for each local profile, or use the Supabase backend with a unique state.supabase.blog_key. Keep config/profiles/ out of version control; it is ignored by Git.


## Local dashboard

Install the optional dashboard extra and run:

    python -m pip install '.[dashboard]'
    autoblog dashboard

The dashboard is local-only and uses a one-time terminal token. See [dashboard.md](dashboard.md) for profile, history and publishing controls.
