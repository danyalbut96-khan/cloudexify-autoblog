# Contributing

Thanks for helping improve Cloudexify AutoBlog.

## Development setup

```bash
git clone https://github.com/danyalbut96-khan/cloudexify-autoblog.git
cd cloudexify-autoblog
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev,cloudflare]"
cp config/settings.example.yml config/settings.yml
```

Add real credentials to your local shell or an ignored `.env` file. Never commit secrets, private configuration, generated state or publication data.

## Before opening a pull request

```bash
python -m compileall -q autoblog
pytest -q
ruff check autoblog tests
python -m build
```

Keep changes focused, add tests for new behaviour, update documentation and add an entry to `CHANGELOG.md`.

## Extension principles

- Keep providers and publishing targets behind small interfaces.
- Make optional integrations opt-in; core installation must not require Cloudflare or Discord.
- Do not silently publish live content. Preserve draft and dry-run safety.
- Never automatically replay an ambiguous remote write.
- Validate external URLs and generated HTML.
- Keep niche-specific instructions in user configuration, not hard-coded application logic.

## Pull requests

Use a feature branch and open a PR against `main`. CI must pass. Do not include credentials, real blog IDs, generated personal content or unrelated formatting changes.
