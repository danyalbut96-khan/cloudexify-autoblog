# Packages and releases

AutoBlog is a standard Python distribution.

- Distribution: `cloudexify-autoblog`
- CLI command: `autoblog`
- Optional extras: `cloudexify-autoblog[cloudflare]`, `cloudexify-autoblog[anthropic]`, `cloudexify-autoblog[dashboard]`, or `cloudexify-autoblog[all]`

## Install from source

```bash
git clone https://github.com/danyalbut96-khan/cloudexify-autoblog.git
cd cloudexify-autoblog
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
autoblog init
```

Anthropic provider support:

    python -m pip install 'cloudexify-autoblog[anthropic]'

Cloudflare R2 support:

```bash
python -m pip install -e ".[cloudflare]"
```

Development tools:

```bash
python -m pip install -e ".[dev,dashboard]"
```

## PyPI installation

After the first public package release:

```bash
python -m pip install cloudexify-autoblog
autoblog init
autoblog validate
autoblog run --topic "A topic for my publication" --dry-run
```

**PyPI publishing is prepared, not yet activated.** Create/claim the project on PyPI, then configure a Trusted Publisher for this GitHub repository, workflow `.github/workflows/release.yml`, and environment `pypi`. Add repository variable `PYPI_PUBLISH_ENABLED=true`. The workflow uses OIDC; do not store a long-lived PyPI token.

## GitHub Releases

When a version tag such as `v0.3.0` is pushed, the release workflow:
1. Runs tests and lint.
2. Builds wheel and source distributions.
3. Validates package metadata.
4. Creates a GitHub Release with release notes and package artifacts.
5. Publishes to PyPI only when Trusted Publisher is configured and enabled.

Do not tag a release until the matching reviewed commit is merged into `main`.

## Release checklist

1. Update `version` in `pyproject.toml` and `autoblog/__init__.py`.
2. Update `CHANGELOG.md`.
3. Run `pytest -q`, `ruff check autoblog tests` and `python -m build`.
4. Merge the release PR.
5. Create and push a matching tag, e.g. `git tag v0.2.0a1 && git push origin v0.2.0a1`.

Use semantic versioning: patch for compatible fixes, minor for compatible features, major for breaking CLI/config changes.

## Other distribution channels

GitHub Releases can host source archives and wheel files. Docker images and standalone binaries (e.g. PyInstaller) are possible future channels; Python package installation remains the supported primary route.

## Commercial use

MIT permits commercial use, modification, redistribution, sublicensing and sale, subject to retaining the copyright and permission notice. A business may build a paid hosted service or modified commercial product using this code. MIT does not grant rights to third-party APIs, trademarks, images, data feeds, models or dependencies beyond their own terms.
