# Optional Discord control Worker

This Cloudflare Worker adds slash-command control for AutoBlog. It is separate from basic Discord webhook notifications and is not required for normal use.

## Commands

- `/autoblog status` — read the latest GitHub Actions run.
- `/autoblog run topic:<topic>` — dispatch a dry-run workflow.
- `/autoblog publish topic:<topic>` — dispatch a run using `app.publish_mode` from the repository configuration.

Only members with Discord Administrator or Manage Server permission can use run/publish. Commands are restricted to the configured guild and channel. Requests are verified using Discord's Ed25519 signature and timestamp; KV deduplication blocks repeated interaction delivery.

## 1. Create Discord application

1. Create an application in the Discord Developer Portal.
2. Add a bot and invite it to your server with the `applications.commands` scope.
3. Copy the Application ID and Public Key.
4. Copy the bot token for command registration only.
5. Set the target server and control-channel IDs.

## 2. Create a GitHub fine-grained token

Create a fine-grained personal access token scoped only to this repository. Grant **Actions: read and write** (for workflow dispatch) and **Metadata: read**. Do not grant Contents write. The token is stored only as a Cloudflare Worker secret.

## 3. Configure Worker

Install Wrangler:

```bash
npm install --save-dev wrangler
npx wrangler login
```

Edit `wrangler.toml` and set the GitHub owner, repository, workflow filename, Discord guild and channel IDs.

Create KV namespace:

```bash
npx wrangler kv namespace create INTERACTION_DEDUPE
```

Copy the returned namespace ID into `wrangler.toml`.

Set secrets:

```bash
npx wrangler secret put DISCORD_PUBLIC_KEY
npx wrangler secret put DISCORD_APPLICATION_ID
npx wrangler secret put GITHUB_DISPATCH_TOKEN
```

Deploy:

```bash
npx wrangler deploy
```

Copy the deployed Worker URL and append `/interactions`. In Discord Developer Portal → General Information → Interactions Endpoint URL, paste that URL.

## 4. Register slash commands

Set these environment variables in your local shell (never commit them):

```bash
export DISCORD_APPLICATION_ID="..."
export DISCORD_GUILD_ID="..."
export DISCORD_BOT_TOKEN="..."
node scripts/register-commands.mjs
```

Run the script from the `discord-worker` directory.

## Security notes

- Keep the GitHub token, bot token and webhook URLs private.
- Restrict Worker secrets and GitHub token to the minimum required.
- The publish command uses the repository's configured mode. If that mode is `live`, it can publish public content.
- Start with `app.publish_mode: draft` and verify the workflow before enabling live mode.
- This Worker dispatches workflows on the upstream `main` branch. A fork owner must update the Worker configuration to their own fork and default branch.
