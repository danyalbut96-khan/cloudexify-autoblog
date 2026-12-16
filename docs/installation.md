# Installation

AutoBlog supports two execution modes: GitHub Actions and local terminal. Both use the same config and Python engine.

## GitHub Actions

1. Fork the repository.
2. Customize the tracked `config/settings.example.yml`; the workflow copies it to the ignored runtime `config/settings.yml` automatically.
3. Add the required secrets described in [secrets.md](secrets.md).
4. Open **Actions → AutoBlog → Run workflow**.
5. Keep the default `dry_run=true` for the first run.
6. Download and inspect the `autoblog-preview` artifact.
7. Set `app.publish_mode: draft` and test Blogger publishing.
8. Switch to `live` only after you have reviewed a successful draft.

Scheduled runs follow the cron in `.github/workflows/autoblog.yml` and the configured publish mode. Manual runs default to dry-run. GitHub cron uses UTC.

## Local installation on Windows 10/11

Use the PowerShell installer in the repository:

    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
    .\scripts\install-windows.ps1

See [Windows installation](windows.md) for options and troubleshooting.

## Local installation on Linux distributions

The portable Bash installer supports Linux distributions with Python 3.11+ and venv:

    bash scripts/install-linux.sh

See [Linux installation](linux.md) for Ubuntu/Debian, Fedora, Arch and manual setup.

## Manual local installation from Git

Python 3.11 or newer:

```bash
git clone https://github.com/danyalbut96-khan/cloudexify-autoblog.git
cd cloudexify-autoblog
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
autoblog init
```

Windows PowerShell activation:

```powershell
.venv\Scripts\Activate.ps1
```

## Install optional integrations

Anthropic, Cloudflare and the dashboard are optional extras. The Linux and Windows installers include the optional integration bundle by default; use the individual extras for manual installation.

Cloudflare R2 requires the optional extra:

```bash
python -m pip install -e ".[cloudflare]"
```

## Local configuration and credentials

`autoblog init` creates `config/settings.yml` and an owner-readable `.env` template. Add the selected AI provider key and any optional Blogger, WordPress, Discord, Cloudflare, Supabase or dashboard values to `.env`. The CLI loads `.env` automatically. Never commit it.

```bash
autoblog validate
autoblog run --topic "A topic relevant to my publication" --dry-run
```

For the complete local command list, see [local-cli.md](local-cli.md).
