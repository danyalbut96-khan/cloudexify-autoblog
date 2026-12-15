# Installation

## GitHub Actions (recommended)

1. Fork this repository.
2. In your fork, create `config/settings.yml` by copying `config/settings.example.yml` and customize it.
3. Add the required GitHub Actions secrets described in [secrets.md](secrets.md).
4. Open **Actions → AutoBlog → Run workflow**.
5. Start with `dry_run=true` and inspect the generated HTML artifact.
6. Configure Blogger credentials and set `app.publish_mode: draft` for the first publishing test.
7. Only switch to `live` after checking the resulting Blogger draft and workflow logs.

GitHub scheduled workflows run in UTC and may start later than the exact scheduled minute. Set the cron expression in `.github/workflows/autoblog.yml` to match your publishing plan.

## Local development

Requires Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-dev.txt
cp config/settings.example.yml config/settings.yml
cp .env.example .env
```

Export credentials before running the CLI. The project does not automatically load `.env` files.

```bash
export GEMINI_API_KEY="..."
python main.py --topic "A topic relevant to my publication" --dry-run
pytest -q
```
