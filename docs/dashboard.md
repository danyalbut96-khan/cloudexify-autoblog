# Local multi-publication dashboard

The optional dashboard lets one local AutoBlog process inspect multiple private configuration profiles, launch previews/drafts, and review recent publication history.

## Install and launch

Install the optional dashboard dependencies in the project virtual environment:

    python -m pip install '.[dashboard]'

Start the dashboard:

    autoblog dashboard

Open http://127.0.0.1:8787. The command prints a one-time login token. You can set AUTOBLOG_DASHBOARD_TOKEN in .env to use a persistent token instead.

## Create publication profiles

Create one configuration per publication:

    autoblog init --config config/profiles/finance.yml
    autoblog init --config config/profiles/technology.yml

The dashboard discovers config/settings.yml as the default profile and YAML files under config/profiles/. Profile files are private and ignored by Git.

For local state, set a distinct state.path for each profile. For shared history across machines, use Supabase with a unique state.supabase.blog_key per publication.

## Run controls

- Dry run is selected by default.
- If the profile is configured for draft publishing, unchecking dry run creates a draft.
- If the profile is configured for live publishing, the dashboard requires typing PUBLISH LIVE before it will start a public run.
- Only one run per profile can be active at a time.
- Recent history comes from the selected profile's configured state backend.

## Security and limitations

The dashboard binds only to localhost. Do not expose its port directly to the public internet. To access a remote Linux machine, keep the dashboard bound to 127.0.0.1 and use an SSH tunnel:

    ssh -L 8787:127.0.0.1:8787 user@your-server

The login token protects the local dashboard session. Keep .env and profile YAML files private. Dashboard job status is held in process memory; publication history is persisted by the configured local or Supabase state backend. The dashboard is a single-user local control panel, not a hosted multi-tenant SaaS service.
