# Linux installation

Cloudexify AutoBlog uses a platform-independent Python package. The supported Linux baseline is Python 3.11+; the installer does not depend on a particular desktop environment or distribution.

## Requirements

- A supported Linux distribution with Python 3.11 or newer.
- Python virtual-environment support (venv) and pip.
- Internet access for package installation and API requests.

Install Python and venv using your distribution's package manager. For example:

- Ubuntu/Debian: sudo apt install python3 python3-venv python3-pip
- Fedora: sudo dnf install python3 python3-pip
- Arch: sudo pacman -S python python-pip

Package names and available Python versions vary by distribution. Confirm with python3 --version.

## Automated installation

From the cloned repository:

    git clone https://github.com/danyalbut96-khan/cloudexify-autoblog.git
    cd cloudexify-autoblog
    bash scripts/install-linux.sh

The installer checks Python, creates an isolated .venv, installs AutoBlog and optional Cloudflare dependencies, then starts setup and validation.

Skip Cloudflare dependencies:

    bash scripts/install-linux.sh --skip-cloudflare

Install without the interactive setup wizard:

    bash scripts/install-linux.sh --skip-setup

## Manual installation

    python3 -m venv .venv
    . .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install .
    autoblog init
    autoblog validate

For Cloudflare Workers AI image generation and R2:

    python -m pip install '.[cloudflare]'

## Run and schedule

    autoblog run --topic "A topic for my publication" --dry-run

Use cron or a systemd timer for recurring runs. AutoBlog executes one cycle and exits; it does not install a background daemon. Prevent overlapping jobs.

## Configuration and secrets

The setup wizard creates config/settings.yml and a private .env template. Put API keys and OAuth credentials in .env, not YAML. Review configuration.md, secrets.md, and local-cli.md.

## Troubleshooting

- Missing venv: install your distribution's Python venv package.
- Python too old: install Python 3.11+ and rerun the installer.
- Permission denied: run the script through bash scripts/install-linux.sh; do not run the application as root.
- Native package installation errors: install the Python development headers and build tools required by your distribution, then retry.
