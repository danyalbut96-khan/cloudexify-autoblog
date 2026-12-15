# Local terminal mode

The local CLI is a first-class execution mode. GitHub Actions is convenient for scheduled runs, but it is not required to run AutoBlog.

## Install from the repository

```bash
git clone https://github.com/danyalbut96-khan/cloudexify/cloudexify-autoblog.git
cd cloudexify-autoblog
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

> Replace the clone URL with your fork URL when working from a fork.

## Initialize configuration

```bash
autoblog init
```

This creates `config/settings.yml` and a starter `.env` file without overwriting existing files. Edit the configuration for your publication.

## Add credentials

Open `.env` and set `GEMINI_API_KEY`. For Blogger publishing also set `BLOGGER_BLOG_ID`, `BLOGGER_CLIENT_ID`, `BLOGGER_CLIENT_SECRET` and `BLOGGER_REFRESH_TOKEN`.

Optional Discord notifications use `DISCORD_WEBHOOK_URL`.

Optional Cloudflare image generation uses `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN`. For live posts containing generated images, also install the Cloudflare extra and configure R2 access key, secret, bucket and public base URL.

## Commands

```bash
autoblog --help
autoblog --version
autoblog init
autoblog validate
autoblog run --topic "A topic relevant to my publication" --dry-run
autoblog run --topic "A topic relevant to my publication"
autoblog run --topic "A topic relevant to my publication" --live
```

- `--dry-run`: generate an HTML preview and local images without publishing.
- Normal `run`: obeys `app.publish_mode` (draft or live).
- `--live`: explicitly overrides the configured mode to live.
- `--no-notify`: suppresses Discord notifications for that run.

Generated previews and local image files are written to `out/`. Local publishing history is stored in `data/state.json`.

## Run continuously

Use your operating system scheduler (cron, systemd timer, Windows Task Scheduler) to invoke `autoblog run` at your preferred interval. Avoid overlapping runs; the current CLI is a one-run process and does not install a background daemon.
