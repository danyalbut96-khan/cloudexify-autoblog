# Architecture

Cloudexify AutoBlog is a single Python application with three supported deployment paths: local Windows 10/11, local Linux distributions, or a short-lived GitHub Actions runner. All use the same Python package, configuration loader and pipeline.

```mermaid
flowchart TD
  A[GitHub Actions / Windows CLI / Linux CLI] --> B[Load YAML + environment]
  B --> C[RSS research or manual topic]
  C --> D[Configured AI provider + fallback]
  D --> E[Article quality and safe HTML]
  E --> F{Image mode}
  F -->|none or Wikimedia Commons| G[Preview / Blogger / WordPress]
  F -->|Cloudflare| H[Workers AI image]
  H --> I{Dry run?}
  I -->|Yes| J[Local image artifact]
  I -->|No| K[R2 upload + public URL verification]
  K --> G
  G --> L[Discord webhook notification]
```

## Modules

| Module | Responsibility |
|---|---|
| `autoblog.cli` | Local CLI commands: init, validate, run, dashboard |\n| `autoblog.dashboard` | Token-protected local multi-publication dashboard |
| `autoblog.config` | YAML loading and configuration validation |
| `autoblog.research` | RSS/Atom topic discovery |
| `autoblog.providers` | AI provider adapters (Gemini and optional Anthropic with failover) |
| `autoblog.content` | Prompt construction and article generation |
| `autoblog.quality` | Content and HTML validation |
| `autoblog.images` | Wikimedia Commons sourcing or optional Cloudflare Workers AI and R2 support |
| `autoblog.publishing` | Publishing adapters (Blogger and WordPress supported) |
| `autoblog.notify` | Optional Discord webhook notifications |
| `autoblog.state` | Atomic local JSON or durable Supabase duplicate history and publish state |

## Execution modes

- **GitHub Actions:** scheduled/manual workflow. GitHub Secrets and Variables are mapped into the process environment. The workflow uses read-only repository permissions; it does not push generated state back to `main`.
- **Local Windows:** PowerShell installer and isolated virtual environment; the CLI writes previews under `out/` and stores state in `data/state.json` or a configured Supabase table.
- **Local Linux:** distribution-independent Bash installer with the same Python CLI, configuration and pipeline.
- **Local dashboard:** optional FastAPI dashboard lists private profiles, starts preview/draft runs and displays recent state history. It binds to localhost only.\n- **Local scheduler:** users may call the CLI through cron, systemd timers or Windows Task Scheduler. No daemon is installed.

Blogger title lookup and WordPress slug lookup are performed before a create request. An ambiguous timed-out create is not automatically replayed. Supabase state can preserve duplicate history across independent GitHub runners.

## Optional services

- Discord webhook: success/failure notifications.
- Cloudflare Workers AI: cover image generation.
- Cloudflare R2: stable public storage for generated images embedded in live posts.
- Supabase: durable per-publication state across machines and GitHub runners.
- Wikimedia Commons: openly licensed images with creator and license attribution.

None of these optional services are required for the core pipeline.

## Current support boundary

| Capability | Status |
|---|---|
| Local CLI and Python package | Implemented |
| GitHub Actions | Implemented |
| RSS/Atom + Gemini + Blogger | Implemented |
| Discord webhook notifications | Implemented |
| Cloudflare Workers AI + R2 | Implemented |
| Discord slash-command Worker | Implemented |
| Anthropic provider and automatic failover | Implemented |
| Wikimedia Commons source search and attribution | Implemented |
| WordPress publishing adapter | Implemented |
| Supabase durable external state store | Implemented |
| Local multi-publication dashboard | Implemented |
