# API keys and GitHub Actions secrets

Create secrets under **Repository → Settings → Secrets and variables → Actions → New repository secret**. Never paste real keys into source files, issues, pull requests, screenshots or workflow logs.

## Required for generation

| Secret | Purpose |
|---|---|
| `GEMINI_API_KEY` | Gemini API access |

## Required for Blogger publishing

| Secret | Purpose |
|---|---|
| `BLOGGER_BLOG_ID` | Destination Blogger blog ID |
| `BLOGGER_CLIENT_ID` | Google OAuth client ID |
| `BLOGGER_CLIENT_SECRET` | Google OAuth client secret |
| `BLOGGER_REFRESH_TOKEN` | OAuth refresh token with Blogger access |

## Create a Gemini API key

1. Open [Google AI Studio](https://aistudio.google.com/).
2. Sign in and create an API key in the API key section.
3. Store the value as the GitHub Actions secret `GEMINI_API_KEY`.
4. Do not commit the key or add it to `settings.yml`.

Check current provider pricing, quotas, regional availability and terms before enabling scheduled generation.

## Blogger API and OAuth

1. In [Google Cloud Console](https://console.cloud.google.com/), create or select a project.
2. Enable **Blogger API v3**.
3. Configure the OAuth consent screen for the intended account and testing/production status.
4. Create an OAuth client ID for a desktop application.
5. Request the Blogger scope: `https://www.googleapis.com/auth/blogger`.
6. Obtain a refresh token for the Google account that owns or can edit the target blog.
7. Find the blog ID using the Blogger API or Blogger settings.
8. Add the four Blogger values as GitHub Actions secrets.

Keep the OAuth client secret and refresh token private. If a token is exposed, revoke it and create a new one.

## Variables versus secrets

Use GitHub **Variables** for non-sensitive configuration only. Credentials, API keys, refresh tokens and webhook URLs belong in **Secrets**.
