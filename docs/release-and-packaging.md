# Packages and releases

AutoBlog is a Python CLI application and can be distributed in several forms.

## Install from source

```bash
git clone https://github.com/danyalbut96-khan/cloudexify-autoblog.git
cd cloudexify-autoblog
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
autoblog init
```

Install optional Cloudflare R2 support:

```bash
python -m pip install -e ".[cloudflare]"
```

Install development tools:

```bash
python -m pip install -e ".[dev]"
```

## PyPI package

The project metadata defines the distribution name `cloudexify-autoblog` and CLI command `autoblog`.

After the package has been published, users will be able to install it with:

```bash
python -m pip install cloudexify-autoblog
autoblog init
autoblog validate
autoblog run --topic "A topic for my publication" --dry-run
```

Cloudflare extra:

```bash
python -m pip install "cloudexify-autoblog[cloudflare]"
```

**Publishing is not enabled yet.** Before the first PyPI release, create/claim the project on PyPI and configure a Trusted Publisher for this GitHub repository, workflow file `.github/workflows/release.yml`, and environment `pypi`. Then add repository variable `PYPI_PUBLISH_ENABLED=true`. The workflow uses OIDC trusted publishing; do not create or store a long-lived PyPI API token.

## Versioning and GitHub Releases

Use semantic versioning:

- Patch: bug fixes, e.g. `0.2.1`.
- Minor: backward-compatible features, e.g. `0.3.0`.
- Major: breaking configuration or CLI changes, e.g. `1.0.0`.

For each release:
1. Update `version` in `pyproject.toml`, `autoblog/__init__.py` and `CHANGELOG.md`.
2. Run tests and build checks.
3. Merge the release PR to `main`.
4. Create and push a matching tag, e.g. `v0.2.0`.
5. The release workflow builds source/wheel distributions and creates a GitHub Release. If PyPI trusted publishing is configured and enabled, it also publishes the package.

Do not publish a version until its release tag points to the reviewed commit on `main`.

## Other distribution options

- **GitHub Releases:** source archives and built wheel/source distributions.
- **PyPI:** standard Python installation with pip.
- **Docker image:** possible future distribution for container deployments.
- **Standalone binaries:** possible later with PyInstaller, but Python package installation is the primary supported route.

## Commercial use and MIT

MIT permits commercial use, modification, redistribution, sublicensing and sale, subject to retaining the copyright and permission notice in copies or substantial portions. A company may build a paid hosted service or modified commercial product from this code. The MIT license does not grant rights to third-party APIs, trademarks, generated content or dependencies beyond their own terms.
