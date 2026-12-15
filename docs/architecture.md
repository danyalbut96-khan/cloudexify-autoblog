# Architecture

Cloudexify AutoBlog uses short-lived GitHub Actions runners. No VPS, daemon, or always-on server is required.

```mermaid
flowchart TD
  A[GitHub Actions schedule or manual run] --> B[Load and validate configuration]
  B --> C[Collect RSS candidates or use manual topic]
  C --> D[Gemini content generation]
  D --> E[HTML, length, category and duplicate checks]
  E -->|Pass| F{Dry run?}
  E -->|Fail| X[Stop and report]
  F -->|Yes| G[Write HTML preview artifact]
  F -->|No| H[Blogger OAuth and duplicate lookup]
  H --> I[Create Blogger draft or live post]
  I --> J[Verify permalink and persist state]
```

## Runtime boundaries

- **Primary runtime:** GitHub Actions.
- **Local runtime:** development, tests and debugging.
- **State:** JSON under `data/`; state files are excluded from version control by default.
- **Secrets:** injected from GitHub Actions Secrets and never stored in YAML or committed files.

## Current MVP support

| Capability | Status |
|---|---|
| Configurable niche, audience, language, categories and timezone | Implemented |
| RSS collection and topic selection | Implemented |
| Gemini JSON article generation | Implemented |
| Deterministic content quality checks | Implemented |
| HTML preview / dry run | Implemented |
| Blogger OAuth publishing and duplicate-title lookup | Implemented |
| GitHub Actions CI and scheduled/manual entry point | Implemented |
| Anthropic provider and provider failover | Planned |
| Wikimedia / Cloudflare image adapters | Planned |
| R2 storage | Planned |
| Discord notifications and control commands | Planned |
| Operations dashboard | Planned |
| Multi-platform publishing adapters | Planned |
