# Local terminal mode

The local CLI is a first-class execution mode. GitHub Actions is convenient for scheduled runs, but it is not required.

## Install

```bash
git clone https://github.com/danyalbut96-khan/cloudexify-autoblog.git
cd cloudexify-autoblog
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

## Initialize

```bash
autoblog init
```

This creates `config/settings.yml` and a local `.env` template. It will not overwrite an existing configuration or environment file. The CLI sets restrictive file permissions on `.env` where the operating system supports them.

Edit the YAML for your niche, language, categories, feeds and publishing mode. Add the Gemini API key to `.env`.

## Commands

```bash
autoblog --help
autoblog --version
autoblog init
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
