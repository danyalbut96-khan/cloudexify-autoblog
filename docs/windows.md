# Windows installation (PowerShell)

Windows 10/11 is one of three supported deployment paths. Linux distributions have a separate Bash installer; GitHub Actions is supported independently. See the Linux guide at linux.md.

## Requirements

- Windows 10 or Windows 11.
- Python 3.11 or newer from https://www.python.org/downloads/windows/.
- PowerShell 5.1 or PowerShell 7.
- Internet access for package installation and API calls.

During Python setup, enable Add python.exe to PATH. The installer prefers the Python Launcher (py -3).

## Automated installation

From PowerShell in the cloned repository:

    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
    .\scripts\install-windows.ps1

The execution-policy setting applies only to the current PowerShell process. The installer checks Python, creates an isolated virtual environment, updates pip, installs AutoBlog with the optional integration bundle, starts the setup wizard and validates the configuration. The bundle includes Anthropic, Cloudflare and the local dashboard.

Skip optional Cloudflare packages:

    .\scripts\install-windows.ps1 -SkipOptionalCloudflare

Install without starting the wizard:

    .\scripts\install-windows.ps1 -SkipSetupWizard

## Manual installation

    py -3 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install --upgrade pip
    .\.venv\Scripts\python.exe -m pip install .
    .\.venv\Scripts\autoblog.exe init
    .\.venv\Scripts\autoblog.exe validate

For Cloudflare image generation and R2:

    .\.venv\Scripts\python.exe -m pip install ".[cloudflare]"

## Run AutoBlog

    .\.venv\Scripts\autoblog.exe --help
    .\.venv\Scripts\autoblog.exe validate
    .\.venv\Scripts\autoblog.exe run --topic "A topic for my publication" --dry-run

You can activate the environment with .\.venv\Scripts\Activate.ps1, then use autoblog directly. If PowerShell blocks activation, use the process-only execution policy command above or invoke autoblog.exe by its full path.

## Configuration choices

The setup wizard writes selected values to config/settings.yml. Publication name, niche, audience, language, timezone, article tone/type, categories, word limits and Gemini model are configurable. The image mode is none, cloudflare or wikimedia. Wikimedia mode adds visible license attribution. Blogger publishing mode is draft or live. Choose draft first; live mode can publish publicly.

Edit config\settings.yml in Notepad or VS Code to change selections later. Run autoblog validate after editing. A non-empty GEMINI_MODEL in .env overrides llm.model in YAML.

Secrets belong in the root .env file, never in YAML or source control. Set the key for the selected provider: GEMINI_API_KEY or ANTHROPIC_API_KEY. Configure both keys if automatic fallback is enabled. Blogger OAuth values or WordPress Application Password credentials are needed only for publishing. Discord, Cloudflare and Wikimedia Commons are optional.

## Generated files

- .venv: isolated Python environment.
- config\settings.yml: publication configuration.
- .env: local credentials; keep private.
- out: previews and local image files.
- data\state.json: local publishing history.

## Troubleshooting

Python not found: reinstall Python 3.11+ with PATH enabled and open a new PowerShell window. Check py -3 --version.

autoblog not found: activate .venv or use .\.venv\Scripts\autoblog.exe.

Script execution blocked: use Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass. Do not change machine-wide policy.

Model errors: confirm that the model identifier is available to your Gemini API key. Check whether GEMINI_MODEL overrides the YAML value.

Cloudflare image errors: choose images.mode cloudflare, install the Cloudflare extra, and configure the Cloudflare account ID and API token. Choose none to disable image generation.

## Uninstall

Back up .env, config\settings.yml and data\state.json if needed, then remove the project folder. This also removes the virtual environment.
