# Linux installation (Bash)

The local installer supports Linux distributions with Python 3.11+, the standard venv module and Bash. It does not require Ubuntu specifically and does not use sudo.

## Requirements

- Any maintained Linux distribution.
- Python 3.11 or newer.
- Python venv support.
- Bash and internet access.

On Ubuntu/Debian, install the venv package if needed:

    sudo apt update
    sudo apt install python3 python3-venv python3-pip

On Fedora:

    sudo dnf install python3 python3-pip

On Arch Linux:

    sudo pacman -S python python-pip

## Automated installation

From the cloned repository:

    bash scripts/install-linux.sh

The installer selects Python 3.13, 3.12, 3.11 or python3 (in that order), verifies the minimum version, creates .venv, installs the optional integration bundle, runs the setup wizard and validates the configuration.

Skip Cloudflare packages while retaining Anthropic and dashboard extras:

    bash scripts/install-linux.sh --skip-cloudflare

Install packages without running the setup wizard:

    bash scripts/install-linux.sh --skip-setup

## Manual installation

    python3 -m venv .venv
    .venv/bin/python -m pip install --upgrade pip
    .venv/bin/python -m pip install .
    .venv/bin/autoblog init
    .venv/bin/autoblog validate

Activate the environment with:

    source .venv/bin/activate

Install optional extras individually if needed:

    python -m pip install '.[anthropic]'
    python -m pip install '.[cloudflare]'
    python -m pip install '.[dashboard]'

## Run and schedule

    .venv/bin/autoblog run --topic "A topic for my publication" --dry-run
    .venv/bin/autoblog dashboard

Use cron or a systemd timer for recurring runs. AutoBlog runs one job and exits; configure your scheduler to avoid overlapping jobs.

## Troubleshooting

- Missing venv module: install your distribution's Python venv package, then rerun the installer.
- Python version too old: install Python 3.11+ and ensure it is available as python3.11, python3.12, python3.13 or python3.
- Permission denied: invoke the script with bash scripts/install-linux.sh; it does not need executable permission.
- Model/API failures: check the selected provider's API key and model ID in .env and config/settings.yml.
- Cloudflare image errors: install the cloudflare extra and configure the Cloudflare account ID and API token.

Keep .env, config/settings.yml and config/profiles/ private. Never commit API keys or service-role credentials.
