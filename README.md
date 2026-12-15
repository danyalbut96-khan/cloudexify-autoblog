<div align="center">

# Cloudexify AutoBlog

### Automated Blogging. Simplified.

**Research → Write → Validate → Publish**

<p>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="MIT License" src="https://img.shields.io/badge/License-MIT-10B981">
  <img alt="GitHub Actions" src="https://img.shields.io/badge/Automation-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white">
  <img alt="Local CLI" src="https://img.shields.io/badge/Mode-Local%20CLI-4B5563?logo=gnubash&logoColor=white">
  <img alt="Version" src="https://img.shields.io/badge/Version-0.3.0-orange">
</p>

**An extensible, self-hosted blog automation toolkit. Run it locally on Windows or Linux, or automate it with GitHub Actions.**

[Quick Start](#-quick-start) · [Local CLI](#-run-locally) · [GitHub Actions](#-run-with-github-actions) · [Integrations](#-optional-integrations) · [Docs](docs/) · [Contributing](CONTRIBUTING.md)

</div>

---

## What is Cloudexify AutoBlog?

Cloudexify AutoBlog is an open-source automation toolkit for people who operate blogs, niche publications and content websites. It helps you discover topics, generate structured articles, validate content, optionally create cover images and publish to a supported blogging platform.

**You choose where it runs.** Use a fork with GitHub Actions for scheduled, serverless automation—or install the Python package and run everything from your own computer or server. Both modes use the same configuration and core engine.

No Cloudexify account, paid dashboard or always-on Cloudexify server is required.

## Why AutoBlog?

- **Niche-independent:** technology, education, travel, food, business, finance or your own subject.
- **Two primary execution modes:** local desktop/server CLI and GitHub Actions; local execution supports Windows 10/11 and Linux distributions.
- **Configuration-first:** publication name, niche, audience, language, tone, categories, feeds and publishing mode are not hard-coded.
- **AI-assisted writing:** Gemini and optional Anthropic providers with structured output and automatic failover.
- **Research input:** RSS/Atom feed collection or a manually supplied topic.
- **Editorial guardrails:** title and description limits, word counts, heading requirements, allowed categories, duplicate-title checks and HTML allow-list validation.
- **Preview before publishing:** dry-run HTML output and generated image artifacts.
- **Publishing adapters:** Blogger and WordPress draft/live publishing with duplicate lookup.
- **Optional Discord alerts:** receive successful-run and failure notifications.
- **Image sources:** Wikimedia Commons openly licensed images with visible attribution, or generated Cloudflare Workers AI images stored in R2.
- **Durable state:** local JSON or Supabase history shared across GitHub Actions runs and publication profiles.
- **Local multi-publication dashboard:** inspect profiles, launch previews/drafts and review recent history.
- **Extensible Python package:** install, import, customize, fork and build your own product.

## Architecture

```mermaid
flowchart TD
  A[GitHub Actions, Local CLI or Dashboard] --> B[Load profile YAML and environment]
  B --> C[RSS feeds or manual topic]
  C --> D[Gemini / Anthropic with fallback]
  D --> E[Content quality and HTML checks]
  E --> F{Image mode}
  F -->|none or Wikimedia| G[Preview / Blogger / WordPress]
  F -->|Cloudflare AI| H[Generate cover image]
  H --> I{Execution mode}
  I -->|Dry run| J[Save image in out/]
  I -->|Publishing| K[Upload and verify Cloudflare R2]
  K --> G
  G --> L[Discord notification]
  B --> M[Local JSON or Supabase state]
```

## Feature matrix

| Capability | 0.3.0 |
|---|---|
| Generic publication configuration | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Local Python CLI and package entry point | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Windows 10/11 installer | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Linux installer | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| GitHub Actions scheduled/manual execution | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| RSS/Atom research and manual topics | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Gemini article generation | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Anthropic provider and automatic failover | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Quality and safe HTML validation | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Blogger and WordPress draft/live publishing | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Discord webhook notifications | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Cloudflare Workers AI cover images | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Cloudflare R2 storage and public URL verification | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Wikimedia Commons sourcing and attribution | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Supabase durable state | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| Local multi-publication dashboard | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |
| PyPI-ready package metadata and release workflow | <img alt="Ready for setup" src="https://img.shields.io/badge/packaging-ready-blue"> |
| Discord slash-command control Worker | <img alt="Yes" src="https://img.shields.io/badge/implemented-yes-brightgreen"> |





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

### Linux installation (Ubuntu and other distributions)

From the cloned repository, run:

```bash
bash scripts/install-linux.sh
```

The installer checks Python 3.11+, creates `.venv`, installs AutoBlog and its optional integrations, then runs the setup wizard and validation. To skip Cloudflare packages:

```bash
bash scripts/install-linux.sh --skip-cloudflare
```

To install without running the wizard:

```bash
bash scripts/install-linux.sh --skip-setup
```

### Windows installation (PowerShell)

From the cloned repository, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\install-windows.ps1
```

The installer checks Python 3.11+, creates `.venv`, installs AutoBlog and its optional integrations, then runs the setup wizard and validation. To skip Cloudflare packages:

```powershell
.\scripts\install-windows.ps1 -SkipOptionalCloudflare
```

To activate an existing virtual environment manually:

```powershell
.venv\Scripts\Activate.ps1
```

### Configure credentials

Open the generated `.env` file and set:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key
```

Edit `config/settings.yml` and configure your publication name, niche, audience, language, categories, RSS sources, AI provider, publishing platform and state backend. Set both AI keys when automatic fallback is enabled.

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
2. Customize the tracked `config/settings.example.yml` in your fork. The workflow copies it to the ignored runtime `config/settings.yml` automatically.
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
| `SUPABASE_SERVICE_ROLE_KEY` | Durable Supabase state |
| `BLOGGER_BLOG_ID` | Blogger publishing |
| `BLOGGER_CLIENT_ID` | Blogger publishing |
| `BLOGGER_CLIENT_SECRET` | Blogger publishing |
| `BLOGGER_REFRESH_TOKEN` | Blogger publishing |

For a minimal dry-run with local state and no image generation, only the selected AI provider key is required. If you enable Supabase state or Cloudflare images, their credentials are also required. Configure both provider keys when automatic fallback is enabled. Blogger OAuth or WordPress credentials are required when publishing. For WordPress, set `WORDPRESS_SITE_URL` and `WORDPRESS_USERNAME` as GitHub Variables; set `WORDPRESS_APP_PASSWORD` as a Secret. For Supabase, set `SUPABASE_URL` as a Variable and `SUPABASE_SERVICE_ROLE_KEY` as a Secret.

## 🔌 Optional integrations

### Discord notifications

Create a channel webhook in Discord (**Edit Channel → Integrations → Webhooks**) and set `DISCORD_WEBHOOK_URL` in your local `.env` or GitHub Actions Secrets.

AutoBlog sends a concise success/failure message with the article title, preview path or published URL. Notifications are optional and do not block publishing if Discord is unavailable.

Guide: [Discord Setup](docs/discord.md).

### Anthropic provider and automatic failover

Set `llm.provider` to `gemini` or `anthropic`. To enable automatic fallback, set `llm.fallback.enabled: true`, choose the other provider and configure its model. The setup wizard can collect both API keys into `.env`. Install the optional SDK with `python -m pip install '.[anthropic]'`.

### Wikimedia Commons image sourcing

Set `images.mode: wikimedia`. AutoBlog selects public-domain, CC0, CC BY or CC BY-SA raster images, excludes non-commercial/no-derivatives licenses, and inserts visible creator and license attribution. Review the original file page before publishing. See [Wikimedia guide](docs/wikimedia.md).

### WordPress publishing

Set `publishing.platform: wordpress`, map every configured content category to its WordPress category ID, and add `WORDPRESS_SITE_URL`, `WORDPRESS_USERNAME` and `WORDPRESS_APP_PASSWORD`. Use a dedicated WordPress user and Application Password. See [WordPress guide](docs/wordpress.md).

### Supabase durable state

Set `state.backend: supabase`, choose a unique `state.supabase.blog_key`, run the supplied SQL schema, and configure `SUPABASE_URL` plus `SUPABASE_SERVICE_ROLE_KEY`. The service-role key stays in `.env` or GitHub Secrets. See [Supabase guide](docs/supabase-state.md).

### Local multi-publication dashboard

Install `python -m pip install '.[dashboard]'` and run `autoblog dashboard`. The local-only dashboard lists profiles, launches preview/draft runs and displays recent state history. See [Dashboard guide](docs/dashboard.md).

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
| `llm.provider`, `llm.model` | Gemini or Anthropic provider and model |
| `llm.fallback` | Optional secondary provider/model for automatic failover |
| `images.mode` | `none`, `cloudflare` or `wikimedia` |
| `publishing.platform` | `blogger` or `wordpress` |
| `state.backend` | `local` or `supabase` |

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

- Never commit API keys, OAuth tokens, WordPress Application Passwords, Supabase service-role keys, Discord webhooks or R2 credentials.
- Keep `config/settings.yml`, `config/profiles/` and `.env` private.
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
- [x] Supabase durable state backend
- [x] Local multi-publication dashboard
- [ ] First public PyPI release

## 📚 Documentation

- [Architecture](docs/architecture.md)
- [Installation](docs/installation.md)
- [Windows installation](docs/windows.md)
- [Linux installation](docs/linux.md)
- [Local CLI](docs/local-cli.md)
- [Configuration](docs/configuration.md)
- [API keys and secrets](docs/secrets.md)
- [Discord notifications and slash-command Worker](docs/discord.md)
- [Cloudflare](docs/cloudflare.md)
- [Wikimedia Commons](docs/wikimedia.md)
- [WordPress](docs/wordpress.md)
- [Supabase state](docs/supabase-state.md)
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
