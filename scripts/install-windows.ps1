[CmdletBinding()]
param([switch]$SkipOptionalCloudflare, [switch]$SkipSetupWizard)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
Write-Host "Cloudexify AutoBlog - Windows installer" -ForegroundColor Cyan
$Py = Get-Command py -ErrorAction SilentlyContinue
if ($Py) { $Python = "py"; $PyArgs = @("-3") } else {
  if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Python 3.11+ not found. Install from https://www.python.org/downloads/windows/ and enable Add python.exe to PATH."
  }
  $Python = "python"; $PyArgs = @()
}
$Ver = & $Python @PyArgs --version 2>&1
if ($LASTEXITCODE -ne 0 -or $Ver -notmatch "Python 3\.(\d+)") { throw "Unable to identify Python: $Ver" }
if ([int]$Matches[1] -lt 11) { throw "Python 3.11+ is required. Detected $Ver" }
Write-Host "Using $Ver"
if (-not (Test-Path ".venv\Scripts\python.exe")) {
  & $Python @PyArgs -m venv .venv
  if ($LASTEXITCODE -ne 0) { throw "Could not create virtual environment." }
}
$VP = Join-Path $Root ".venv\Scripts\python.exe"
& $VP -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed." }
if ($SkipOptionalCloudflare) { & $VP -m pip install ".[anthropic,dashboard]" } else { & $VP -m pip install ".[all]" }
if ($LASTEXITCODE -ne 0) { throw "AutoBlog package installation failed." }
Write-Host "Installation completed." -ForegroundColor Green
Write-Host "CLI path: .\.venv\Scripts\autoblog.exe"
if (-not $SkipSetupWizard) {
  & ".\.venv\Scripts\autoblog.exe" init
  if ($LASTEXITCODE -ne 0) { throw "Setup wizard failed." }
  & ".\.venv\Scripts\autoblog.exe" validate
  if ($LASTEXITCODE -ne 0) { throw "Configuration validation failed. Review config\settings.yml and .env." }
}
