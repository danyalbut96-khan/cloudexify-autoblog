<div align="center">

# Cloudexify AutoBlog

### Automated Blogging. Simplified.

**Research → Write → Validate → Publish**

<p>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="MIT License" src="https://img.shields.io/badge/License-MIT-10B981">
  <img alt="GitHub Actions" src="https://img.shields.io/badge/Automation-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white">
  <img alt="Local CLI" src="https://img.shields.io/badge/Mode-Local%20CLI-4B5563?logo=gnubash&logoColor=white">
  <img alt="Version" src="https://img.shields.io/badge/Version-0.2.0--alpha-orange">
</p>

**An extensible, self-hosted blog automation toolkit. Run it from GitHub Actions or your own terminal.**

[Quick Start](#-quick-start) · [Local CLI](#-run-locally) · [GitHub Actions](#-run-with-github-actions) · [Integrations](#-optional-integrations) · [Docs](docs/) · [Contributing](CONTRIBUTING.md)

</div>

---

## What is Cloudexify AutoBlog?

Cloudexify AutoBlog is an open-source automation toolkit for people who operate blogs, niche publications and content websites. It helps you discover topics, generate structured articles, validate content, optionally create cover images and publish to a supported blogging platform.

**You choose where it runs.** Use a fork with GitHub Actions for scheduled, serverless automation—or install the Python package and run everything from your own computer or server. Both modes use the same configuration and core engine.

No Cloudexify account, paid dashboard or always-on Cloudexify server is required.

## Why AutoBlog?

- **Niche-independent:** technology, education, travel, food, business, finance or your own subject.
- **Three deployment paths:** local Windows 10/11, local Linux distributions, or GitHub Actions with optional Cloudflare services.
- **Configuration-first:** publication name, niche, audience, language, tone, categories, feeds and publishing mode are not hard-coded.
- **AI-assisted writing:** Gemini and optional Anthropic providers, structured article output and automatic failover.
- **Research input:** RSS/Atom feed collection or a manually supplied topic.
- **Editorial guardrails:** title and description limits, word counts, heading requirements, allowed categories, duplicate-title checks and HTML allow-list validation.
- **Preview before publishing:** dry-run HTML output and generated image artifacts.
- **Blogger publishing:** OAuth-based draft or live publishing with duplicate lookup and permalink verification.
- **Optional Discord alerts:** receive successful-run and failure notifications.
- **Optional Anthropic failover:** use a second AI provider when the primary provider fails.
- **Optional Wikimedia Commons images:** source openly licensed images with creator and license attribution.
- **Optional Cloudflare images:** generate cover art with Workers AI and store public assets in R2.
- **Extensible Python package:** install, import, customize, fork and build your own product.

## Architecture

```mermaid
flowchart TD
  A[GitHub Actions or Local CLI] --> B[Load YAML and environment]
  B --> C[RSS feeds or manual topic]
  C --> D[Gemini provider]
  D --> E[Content quality and HTML checks]
  E --> F{Image mode}
  F -->|none| G[Preview / Blogger]
  F -->|Cloudflare AI| H[Generate cover image]
  H --> I{Execution mode}
  I -->|Dry run| J[Save image in out/]
  I -->|Publishing| K[Upload and verify Cloudflare R2]
  K --> G
  G --> L[Discord notification]
```

## Feature matrix

| Capability | 0.2.0a1 (development) |
|---|---|
| Generic publication configuration | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Local Python CLI and package entry point | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Windows 10/11 local installer | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Linux local installer | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| GitHub Actions scheduled/manual execution | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| RSS/Atom research and manual topics | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Gemini article generation | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Anthropic provider and automatic failover | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Quality and safe HTML validation | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Blogger and WordPress draft/live publishing | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Discord webhook notifications | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Cloudflare Workers AI cover images | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Cloudflare R2 storage and public URL verification | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Wikimedia Commons openly licensed image sourcing with attribution | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| PyPI-ready package metadata and release workflow | <img alt="Ready for setup" src="https://img.shields.io/badge/packaging-ready-blue"> |
| Discord slash-command control Worker | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Supabase durable state backend | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Local multi-publication dashboard | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |

| Dashboard and multi-blog management | <img alt="Planned" src="https://img.shields.io/badge/planned-later-lightgrey"> |

The status table distinguishes shipped functionality from future work. Optional integrations are not required to run the core engine. The slash-command Worker is a separate Cloudflare deployment.

## 🚀 Quick start

### Option A — Install the Python package

Once a version is published to PyPI:

```bash
python -m pip install cloudexify-autoblog
autoblog init
autoblog validate
```

The PyPI project still needs its first publication and Trusted Publisher setup. Until then, use Option B or install from the Git repository.

### Option B — Install from GitHub

```bash
git clone https://github.com/danyalbut96-khan/cloudexify-autoblog.git
cd cloudexify-autoblog

python -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -e .
autoblog init
```

### Windows installation (PowerShell)

From the cloned repository, run the Windows installer:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\install-windows.ps1
```

The installer creates `.venv`, installs AutoBlog and its optional Cloudflare dependencies, then runs `autoblog init` and `autoblog validate`. To skip the optional Cloudflare dependencies, use:

```powershell
.\scripts\install-windows.ps1 -SkipOptionalCloudflare
```

To activate an existing virtual environment manually:

```powershell
.venv\Scripts\Activate.ps1
```

### Linux installation

Ubuntu, Debian, Fedora, Arch and other distributions with Python 3.11+ can use the portable Linux installer:

    bash scripts/install-linux.sh

Skip optional Cloudflare packages with --skip-cloudflare. See the [Linux installation guide](docs/linux.md) for distribution prerequisites and manual installation.

### Configure credentials

Open the generated `.env` file and set:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
```

Edit `config/settings.yml` and configure your publication name, niche, audience, language, categories and RSS sources.

### Validate and run a preview

```bash
autoblog validate
autoblog run --topic "A useful topic for my readers" --dry-run
```

Your preview is saved under `out/`. No Blogger credentials are needed for a dry-run.

## 💻 Run locally

The local CLI is a supported operating mode—not just a developer utility.

| Command | Purpose |
|---|---|
| `autoblog --help` | Show all commands |
| `autoblog --version` | Show installed version |
| `autoblog init` | Create config and a private local `.env` template |
| `autoblog validate` | Validate YAML configuration |
| `autoblog run --topic "..." --dry-run` | Generate a preview only |
| `autoblog run --topic "..."` | Run according to configured draft/live mode |
| `autoblog run --topic "..." --live` | Explicitly override to public live publishing |
| `autoblog run --no-notify` | Disable Discord notification for one run |

You can schedule the CLI with cron, systemd timers or Windows Task Scheduler. The CLI runs one job and exits; it does not install a background daemon.

See [Local CLI Guide](docs/local-cli.md).

## ⚙️ Run with GitHub Actions

GitHub Actions is useful when you want scheduled automation without maintaining a server.

1. Fork this repository.
2. Customize the tracked `config/settings.example.yml` in your fork (publication name, niche, categories, feeds, providers and state backend). The workflow copies it to the ignored runtime `config/settings.yml` automatically.
4. Add the required values under **Settings → Secrets and variables → Actions**.
5. Open **Actions → AutoBlog → Run workflow**.
6. Keep the default `dry_run` enabled for the first run.
7. Download and inspect the `autoblog-preview` artifact.
8. Test Blogger draft mode before switching your config to live.

Scheduled runs follow the cron schedule in `.github/workflows/autoblog.yml` and the configured `app.publish_mode`. Manual runs default to dry-run. GitHub cron uses UTC.

### Required secrets

| Secret | Needed for |
|---|---|
| `GEMINI_API_KEY` | Gemini article generation |
| `ANTHROPIC_API_KEY` | Anthropic article generation or fallback |
| `WORDPRESS_APP_PASSWORD` | WordPress REST publishing |
| `SUPABASE_SERVICE_ROLE_KEY` | Durable Supabase state backend |
| `BLOGGER_BLOG_ID` | Blogger publishing |
| `BLOGGER_CLIENT_ID` | Blogger publishing |
| `BLOGGER_CLIENT_SECRET` | Blogger publishing |
| `BLOGGER_REFRESH_TOKEN` | Blogger publishing |

Only the selected provider's API key is required for a dry-run; configure both keys when automatic fallback is enabled. Blogger OAuth credentials or WordPress credentials are required when publishing. For WordPress, set `WORDPRESS_SITE_URL` and `WORDPRESS_USERNAME` as GitHub Variables and `WORDPRESS_APP_PASSWORD` as a Secret. For Supabase, set `SUPABASE_URL` as a Variable and `SUPABASE_SERVICE_ROLE_KEY` as a Secret.

## 🔌 Optional integrations

### Discord notifications

Create a channel webhook in Discord (**Edit Channel → Integrations → Webhooks**) and set `DISCORD_WEBHOOK_URL` in your local `.env` or GitHub Actions Secrets.

AutoBlog sends a concise success/failure message with the article title, preview path or published URL. Notifications are optional and do not block publishing if Discord is unavailable.

Guide: [Discord Setup](docs/discord.md).

### Supabase durable state

The default local JSON history is suitable for one machine. For durable duplicate-title history across GitHub Actions runs or multiple publication profiles, set `state.backend: supabase` and configure a unique `state.supabase.blog_key`. The service-role key stays in .env or GitHub Actions Secrets and is never exposed to a browser.

Guide: [Supabase durable state](docs/supabase-state.md).

### WordPress publishing

Set `publishing.platform: wordpress`, map every configured category to its WordPress category ID, and add WORDPRESS_SITE_URL, WORDPRESS_USERNAME and WORDPRESS_APP_PASSWORD to .env or GitHub Actions settings. The adapter creates drafts by default, checks existing post slugs before creating, and supports live publishing when explicitly configured.

Guide: [WordPress publishing](docs/wordpress.md).

### Wikimedia Commons image sourcing

Set `images.mode: wikimedia` to search for openly licensed images. AutoBlog accepts public-domain, CC0, CC BY and CC BY-SA raster images, rejects non-commercial/no-derivatives licenses, and adds visible creator and license attribution to the article. A JSON attribution record is saved under `out/`.

No API key or optional dependency is required. Review the original Commons file page before publishing, especially for commercial use and ShareAlike terms.

Guide: [Wikimedia Commons image sourcing](docs/wikimedia.md).

### Cloudflare Workers AI + R2

Cloudflare is optional. The core workflow does not need it.

To generate cover images, set `images.mode: cloudflare` and configure:

- `CLOUDFLARE_ACCOUNT_ID` — GitHub Variable or local environment.
- `CLOUDFLARE_API_TOKEN` — GitHub Secret or local environment.
- `CF_IMAGE_MODEL` — optional model override.

For live Blogger posts with generated images, configure R2 as well:

- `R2_ACCESS_KEY_ID`
- `R2_SECRET_ACCESS_KEY`
- `R2_BUCKET_NAME`
- `R2_PUBLIC_BASE_URL`

Install the optional dependency:

```bash
python -m pip install -e ".[cloudflare]"
```

Dry-runs save images under `out/`. Live publishing uploads the image to R2, checks the stored object and verifies the public HTTPS URL before embedding it into the article.

Guide: [Cloudflare Setup](docs/cloudflare.md).

## 🧩 Configuration

All publication-specific values belong in `config/settings.yml`. Keep secrets in `.env` or GitHub Secrets.

| Key | Description |
|---|---|
| `app.name` | Publication name |
| `app.niche` | Subject area |
| `app.audience` | Target readers |
| `app.language` | Content language |
| `app.timezone` | Publication timezone metadata |
| `app.publish_mode` | `draft` or `live` |
| `content.categories` | Allowed category labels |
| `content.min_words` / `max_words` | Article length bounds |
| `research.feeds` | RSS/Atom source URLs |
| `llm.provider`, `llm.model` | Primary AI provider and model identifier |
| `llm.fallback` | Optional secondary provider and model for automatic failover |
| `publishing.platform` | `blogger` or `wordpress` |
| `images.mode` | `none`, `cloudflare` or `wikimedia` |

Full guide: [Configuration](docs/configuration.md).

## 📦 Packages and releases

AutoBlog is structured as a standard Python distribution:

- Distribution: `cloudexify-autoblog`
- CLI executable: `autoblog`
- Optional extras: `cloudexify-autoblog[cloudflare]`, `cloudexify-autoblog[anthropic]`, `cloudexify-autoblog[dashboard]`, `cloudexify-autoblog[all]`
- Source and wheel archives: GitHub Release assets
- PyPI publishing: prepared with GitHub Actions OIDC Trusted Publishing

PyPI publication is not active until the project is registered/configured on PyPI and the repository variable `PYPI_PUBLISH_ENABLED=true` is enabled. See [Release & Packaging](docs/release-and-packaging.md).

## 🛡️ Security and repository governance

- Never commit API keys, OAuth tokens, Discord webhooks or R2 credentials.
- Keep `config/settings.yml` and `.env` private.
- Use dry-run and Blogger draft mode before live publishing.
- Avoid automatic retries for ambiguous remote create requests.
- Review generated content and source claims before publication.
- Protect `main` with required pull requests and CI checks.

See [Security Policy](SECURITY.md) and [Main Branch Protection](docs/branch-protection.md).

## 🧑‍💻 Extend and contribute

AutoBlog is MIT-licensed. You can fork it, modify it, build integrations, create a hosted service or sell a modified commercial product, while preserving the required MIT notices.

Contributions should keep providers and publishing adapters modular, optional integrations opt-in, and secrets out of source control.

Read [CONTRIBUTING.md](CONTRIBUTING.md).

## 🗺️ Roadmap

- [x] Local CLI and installable Python package foundation
- [x] GitHub Actions scheduled/manual mode
- [x] Gemini + RSS + Blogger core
- [x] Discord webhook notifications
- [x] Cloudflare Workers AI + R2 cover-image path
- [x] Discord slash-command control Worker
- [x] Anthropic provider and automatic failover
- [x] Wikimedia Commons image search and attribution
- [x] WordPress publishing adapter
- [x] Supabase durable external state backend
- [x] Local multi-publication dashboard
- [ ] First public PyPI release

## 📚 Documentation

- [Architecture](docs/architecture.md)
- [Installation overview](docs/installation.md)
- [Windows installation](docs/windows.md)
- [Linux installation](docs/linux.md)
- [Local CLI](docs/local-cli.md)
- [Configuration](docs/configuration.md)
- [API keys and secrets](docs/secrets.md)
- [Discord notifications and slash-command Worker](docs/discord.md)
- [Cloudflare](docs/cloudflare.md)
- [Wikimedia Commons images](docs/wikimedia.md)
- [WordPress publishing](docs/wordpress.md)
- [Supabase durable state](docs/supabase-state.md)
- [Local dashboard](docs/dashboard.md)
- [Release and packaging](docs/release-and-packaging.md)
- [Branch protection](docs/branch-protection.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Security policy](SECURITY.md)

## 📄 License

MIT License. See [LICENSE](LICENSE) and [third-party notices](LICENSE-THIRD-PARTY.md).

<div align="center">

**Cloudexify AutoBlog — Automated Blogging. Simplified.**

</div>
