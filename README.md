<div align="center">

# Cloudexify AutoBlog

### Automated Blogging. Simplified.

**Research → Write → Validate → Publish**

<p>
<img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white">
<img alt="Windows" src="https://img.shields.io/badge/Desktop-Windows%2010%2F11-0078D4?logo=windows&logoColor=white">
<img alt="MIT" src="https://img.shields.io/badge/License-MIT-10B981">
<img alt="GitHub Actions" src="https://img.shields.io/badge/Automation-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white">
</p>

**A configurable, self-hosted blog automation toolkit. Local desktop setup is Windows-first for this release.**

[Windows Quick Start](#windows-quick-start) · [GitHub Actions](#github-actions) · [Configuration](#configuration) · [Integrations](#integrations) · [Documentation](docs/)

</div>

---

## What it does

Cloudexify AutoBlog automates topic research, AI-assisted article generation, content validation, optional cover-image generation and Blogger publishing.

Current local desktop support targets Windows 10/11. Linux and macOS local installer support is deferred to a later release. GitHub Actions is independently supported.

- Configurable publication name, niche, audience, language and timezone.
- RSS/Atom research or manually supplied topics.
- Gemini article generation with a configurable model ID.
- Configurable article type, tone, categories and word limits.
- Blogger draft/live publishing.
- Optional Discord notifications.
- Optional Cloudflare Workers AI images and R2 storage.
- Local preview generation and dry-run mode.
- GitHub Actions scheduled and manual runs.
- MIT license; fork, modify, extend and redistribute.

## Windows Quick Start

### 1. Requirements

Install Python 3.11+ from https://www.python.org/downloads/windows/. During installation, enable Add python.exe to PATH. Git for Windows is recommended.

### 2. Clone

    git clone https://github.com/danyalbut96-khan/cloudexify-autoblog.git
    cd cloudexify-autoblog

### 3. Install and configure

Open PowerShell in the repository:

    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
    .\scripts\install-windows.ps1

This creates an isolated .venv, installs AutoBlog and optional Cloudflare dependencies, launches the setup wizard and validates the configuration.

To skip Cloudflare dependencies:

    .\scripts\install-windows.ps1 -SkipOptionalCloudflare

To install without launching the wizard:

    .\scripts\install-windows.ps1 -SkipSetupWizard

### 4. Add your API key

Open the root .env file and set GEMINI_API_KEY. Add Blogger OAuth credentials only when you are ready to publish. Discord and Cloudflare are optional.

### 5. Validate and preview

    .\.venv\Scripts\autoblog.exe validate
    .\.venv\Scripts\autoblog.exe run --topic "A useful topic for my readers" --dry-run

Inspect the generated preview in out\ before publishing. Dry-run still calls the AI API and may incur provider charges, but does not publish.

Full guide: [Windows installation and troubleshooting](docs/windows.md).

## Configuration: your selections are used

The setup wizard saves its answers in config/settings.yml. Future runs read those saved settings.

| Setting | Purpose |
|---|---|
| app.name, app.niche, app.audience | Publication identity and readership |
| app.language, app.timezone | Article language and timezone |
| app.publish_mode | Blogger draft or live mode |
| content.article_type, content.tone | Editorial type and writing style |
| content.categories, default_category | Allowed labels |
| content.min_words, max_words | Article length |
| llm.model | Gemini model identifier |
| images.mode | none or cloudflare |
| images.model | Cloudflare image model |
| research.feeds | RSS/Atom sources |

Edit config\settings.yml in Notepad or VS Code whenever you want to change a choice. Run autoblog validate afterwards. A non-empty GEMINI_MODEL in .env intentionally overrides llm.model.

Keep credentials in .env. Never put secrets in YAML or commit .env.

## GitHub Actions

You can also fork this repository and run automation in GitHub Actions without keeping your PC on.

1. Fork the repository.
2. Copy config/settings.example.yml to config/settings.yml in your fork.
3. Customize the publication configuration.
4. Add credentials under Settings → Secrets and variables → Actions.
5. Open Actions → AutoBlog → Run workflow.
6. Keep manual dry_run enabled for the first run and inspect the preview artifact.
7. Test Blogger draft publishing before switching to live mode.

Scheduled runs follow .github/workflows/autoblog.yml. GitHub cron uses UTC.

## Integrations

**Discord:** Set DISCORD_WEBHOOK_URL in .env or GitHub Actions Secrets. See [Discord setup](docs/discord.md).

**Cloudflare Workers AI:** Set images.mode to cloudflare and configure CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN.

**Cloudflare R2:** Configure R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_BUCKET_NAME and R2_PUBLIC_BASE_URL for public generated images in live Blogger posts.

See [Cloudflare setup](docs/cloudflare.md).

## Commands (PowerShell)

    .\.venv\Scripts\autoblog.exe --help
    .\.venv\Scripts\autoblog.exe --version
    .\.venv\Scripts\autoblog.exe init
    .\.venv\Scripts\autoblog.exe validate
    .\.venv\Scripts\autoblog.exe run --topic "Your article topic" --dry-run
    .\.venv\Scripts\autoblog.exe run --topic "Your article topic"

The CLI runs one cycle and exits. Use Windows Task Scheduler for recurring local runs and prevent overlapping executions.

## Current platform scope

| Capability | Status |
|---|---|
| Windows local installer and guide | Added in this development branch |
| Interactive configurable setup | Available; wizard improvements in progress |
| GitHub Actions | Supported |
| Gemini, RSS and Blogger | Supported |
| Discord notifications | Optional |
| Cloudflare images and R2 | Optional |
| Linux/macOS local installers | Deferred |
| Other LLM providers and publishing platforms | Future work |
| First PyPI publication | Requires project registration and publishing setup |

## Documentation

- [Windows installation](docs/windows.md)
- [Installation overview](docs/installation.md)
- [Local CLI](docs/local-cli.md)
- [Configuration](docs/configuration.md)
- [Secrets](docs/secrets.md)
- [Discord](docs/discord.md)
- [Cloudflare](docs/cloudflare.md)
- [Architecture](docs/architecture.md)
- [Packaging and releases](docs/release-and-packaging.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Contributing](CONTRIBUTING.md)
- [Security](SECURITY.md)

## License

MIT. You may use, modify, redistribute and sell modified versions while preserving the required copyright and license notices. See LICENSE and LICENSE-THIRD-PARTY.md.

<div align="center">

**Cloudexify AutoBlog — Automated Blogging. Simplified.**

</div>
