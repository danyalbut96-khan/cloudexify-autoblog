# Configuration

Copy the example configuration:

```bash
cp config/settings.example.yml config/settings.yml
```

Edit `config/settings.yml` before running the workflow.

## Main sections

- `app`: publication name, audience, niche, language, timezone and publish mode.
- `content`: category allow-list, article length, headings, tone and editorial instructions.
- `research`: RSS feed list, maximum age, candidate limit and network timeout.
- `llm`: provider, model, output token cap and temperature.
- `publishing`: target platform and Blogger settings.
- `images`: currently `none`; image adapters are planned.
- `quality`: duplicate-title and source requirements.

The MVP currently supports Gemini and Blogger. Unsupported providers/platforms are rejected during configuration validation rather than silently ignored.

## Safe publishing

Start with `app.publish_mode: draft`. Use manual workflow dispatch with dry-run enabled to verify generation without publishing. After a successful preview and credential check, switch to `live` deliberately. Live publishing can create public content on your blog.
