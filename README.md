<div align="center">

# Cloudexify AutoBlog

### Automated Blogging. Simplified.

<p><strong>Research → Write → Validate → Publish</strong></p>

<p>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="GitHub Actions" src="https://img.shields.io/badge/Runtime-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-10B981">
  <img alt="Status" src="https://img.shields.io/badge/Release-0.1.0%20MVP-orange">
</p>

**An open-source, configurable blog automation starter for creators and publishers.**

[Getting Started](#-get-started) · [Configuration](#-configure-your-publication) · [Documentation](docs/) · [Security](SECURITY.md)

</div>

---

## What is AutoBlog?

Cloudexify AutoBlog helps automate the repetitive parts of running a publication. Configure a niche, audience, language, categories and research feeds; the workflow can collect a topic, draft an article with an AI provider, run deterministic quality checks and send the result to Blogger.

It is designed to run on **GitHub Actions**. You do not need to rent a VPS or keep a computer running.

> **Current release:** 0.1.0 MVP. The working core currently supports Gemini, RSS/Atom research, article validation, HTML previews and Blogger publishing. Additional providers, image services, dashboards, notifications and publishing platforms are documented as planned—not presented as shipped features.

## Why use it?

- **Your niche, your rules** — configure any subject area, audience, language and editorial tone.
- **Scheduled execution** — run on a GitHub Actions schedule or start a manual run.
- **Research-assisted writing** — select candidate topics from configured RSS/Atom feeds.
- **Quality gates** — check required fields, category allow-lists, article length, headings, duplicate titles and safe HTML.
- **Preview first** — generate a local HTML preview or workflow artifact before publishing.
- **Blogger adapter** — create a draft or live post through Blogger API v3.
- **Self-hosted configuration** — your repository, settings and credentials remain under your control.

## How it works

```mermaid
flowchart TD
  A[GitHub Actions] --> B[Load publication settings]
  B --> C[RSS research or manual topic]
  C --> D[Gemini article generation]
  D --> E[Quality and HTML validation]
  E -->|Rejected| F[Stop and report]
  E -->|Accepted| G{Dry run?}
  G -->|Yes| H[HTML preview artifact]
  G -->|No| I[Blogger duplicate lookup]
  I --> J[Create draft or live post]
  J --> K[Verify permalink and save state]
```

See [Architecture](docs/architecture.md) for component boundaries and the current feature matrix.

## ✨ Feature status

| Feature | 0.1.0 status |
|---|---|
| Configurable niche, audience, language, categories | Implemented |
| RSS/Atom topic collection | Implemented |
| Gemini article generation | Implemented |
| Deterministic quality checks | Implemented |
| HTML preview / dry run | Implemented |
| Blogger publishing | Implemented |
| GitHub Actions CI + scheduled/manual workflow | Implemented |
| Anthropic provider and automatic failover | Planned |
| Wikimedia / Cloudflare image pipeline and R2 | Planned |
| Discord notifications / slash commands | Planned |
| Operations dashboard | Planned |
| WordPress and other publishing adapters | Planned |

## 🚀 Get started

### 1. Fork the repository

Click **Fork** at the top of this repository. Work from your own fork so your configuration, workflow runs and credentials are isolated.

### 2. Add your publication configuration

In your fork, create `config/settings.yml` by copying `config/settings.example.yml`.

Edit at least the publication name, niche, target audience, language, timezone, categories, word-count requirements, RSS feeds and publish mode.

See the [Configuration Guide](docs/configuration.md).

### 3. Add your Gemini API key

1. Open [Google AI Studio](https://aistudio.google.com/).
2. Create an API key.
3. In your GitHub repository, open **Settings → Secrets and variables → Actions**.
4. Select **New repository secret**.
5. Name it `GEMINI_API_KEY` and paste the key as its value.

Never place API keys in `settings.yml`, source code, commits or screenshots.

### 4. Run a safe preview

Open **Actions → AutoBlog → Run workflow**. Keep `dry_run` enabled. You can enter a manual topic or leave it blank to select from your configured feeds.

When the workflow completes, open its **Artifacts** section and download `autoblog-preview`. Inspect the HTML before enabling publishing.

### 5. Connect Blogger

To publish to Blogger, create Google Cloud OAuth credentials and add these repository secrets:

- `BLOGGER_BLOG_ID`
- `BLOGGER_CLIENT_ID`
- `BLOGGER_CLIENT_SECRET`
- `BLOGGER_REFRESH_TOKEN`

Follow the complete [API keys and Blogger setup guide](docs/secrets.md).

### 6. Test with a Blogger draft

Set `app.publish_mode: draft` in `config/settings.yml`. Disable dry-run for a manual workflow dispatch. Confirm that the article appears as a Blogger draft and review it.

### 7. Enable live publishing deliberately

Only after reviewing a successful draft, set `app.publish_mode: live`. Then run manually and verify the public post. Live mode can publish content to your real blog.

## ⚙️ Configure your publication

All publication-specific settings live in `config/settings.yml`. The example file includes comments and safe defaults.

| Setting | What it controls |
|---|---|
| `app.name` | Publication name |
| `app.niche` | Subject area |
| `app.audience` | Intended readers |
| `app.language` | Output language |
| `app.timezone` | Publication timezone metadata |
| `app.publish_mode` | `draft` or `live` |
| `content.categories` | Allowed labels/categories |
| `content.min_words` / `max_words` | Article length boundaries |
| `content.min_headings` | Minimum H2 headings |
| `research.feeds` | RSS/Atom source list |
| `llm.model` | Gemini model |
| `quality` | Deterministic validation policy |

**Important:** changing the timezone does not automatically convert the cron schedule. GitHub Actions cron expressions are UTC; edit `.github/workflows/autoblog.yml` when changing the schedule.

## 🧰 Local development

Python 3.11 or newer is required.

```bash
git clone https://github.com/danyalbut96-khan/cloudexify-autoblog.git
cd cloudexify-autoblog

python -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r requirements-dev.txt

cp config/settings.example.yml config/settings.yml
cp .env.example .env
```

Export your credentials in the shell (the project does not auto-load `.env`):

```bash
export GEMINI_API_KEY="your-key"
python main.py --topic "A topic relevant to my blog" --dry-run
```

Run checks:

```bash
python -m compileall -q autoblog main.py
pytest -q
ruff check autoblog tests main.py
```

## 🔐 Security

- Store credentials in GitHub Actions Secrets.
- Keep real `settings.yml`, `.env`, and local state files out of version control.
- Use least-privilege credentials.
- Do not run live publishing on untrusted pull-request code.
- Inspect generated content and sources before public release.
- Never blindly retry a timed-out Blogger write; first check whether the post exists.

Read [SECURITY.md](SECURITY.md) and [Secrets Setup](docs/secrets.md).

## 🗺️ Roadmap

1. Harden core research, generation, quality and publishing pipeline.
2. Add provider abstraction and optional Anthropic fallback.
3. Add image sourcing, optional Workers AI generation and R2 storage.
4. Add durable state reconciliation, retry workflow and operational reporting.
5. Add optional Discord notifications and control commands.
6. Add dashboard and more publishing adapters.
7. Expand integration tests and release packaging.

## 🤝 Contributing

Issues and pull requests are welcome. Please include reproduction steps, expected behaviour and relevant workflow logs with all secrets removed. See the repository's security policy before reporting vulnerabilities.

## 📄 License

Released under the [MIT License](LICENSE).

<div align="center">

**Cloudexify AutoBlog — Automated Blogging. Simplified.**

</div>
