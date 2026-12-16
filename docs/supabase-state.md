# Durable state with Supabase

AutoBlog supports local JSON state (default) and an optional Supabase Postgres backend. Supabase state prevents duplicate-title checks from resetting between ephemeral GitHub Actions runners.

## 1. Create the table

In the Supabase SQL Editor, run the schema in docs/sql/supabase-state.sql. The table uses a unique key on blog_key + normalized title and has Row Level Security enabled without public policies.

## 2. Configure the project

Set these values in the local .env file or GitHub Actions:

- SUPABASE_URL — project HTTPS URL (Variable).
- SUPABASE_SERVICE_ROLE_KEY — service-role key (Secret; never expose it to a browser or client application).

Set state in config/settings.yml:

    state:
      backend: supabase
      supabase:
        blog_key: finance-publication
        table: autoblog_state

Create one private configuration file per publication with autoblog init --config config/profiles/name.yml. Each publication must use its own stable blog_key. The key scopes history for that blog; multiple profiles can share one Supabase project/table without mixing duplicate-title history.

## 3. Validate and run

Run autoblog validate, then a dry-run. During a real publish, AutoBlog queries the remote title history and upserts the result after the publisher confirms it.

If Supabase is unavailable or the schema/key is wrong, AutoBlog stops rather than silently falling back to local state. This avoids accidental duplicate publishing after a transient backend failure.

## Security

The service-role key bypasses Row Level Security. Store it only in .env or GitHub Actions Secrets. Never embed it in frontend JavaScript, a dashboard bundle, public config, or a mobile app. Keep the table without public policies and rotate the key if exposed.

Local JSON remains the default and needs no external service.
