# Troubleshooting

## Configuration file missing

Copy `config/settings.example.yml` to `config/settings.yml`. The example is intentionally not loaded automatically.

## No RSS topic found

Check that each feed URL is reachable over HTTPS and returns a valid RSS or Atom feed. If feeds are empty or stale, provide a manual topic with `--topic`.

## Gemini authentication or quota errors

Confirm `GEMINI_API_KEY` is configured as a repository secret. Check API access, model availability, quota, billing and regional restrictions in Google AI Studio / Google Cloud.

## Quality gate rejects an article

Review the workflow summary and adjust the niche-specific prompt or word limits. Do not lower quality requirements merely to force publication. Generated content should be fact-checked before public release.

## Blogger authentication fails

Verify the blog ID, OAuth client ID/secret, refresh token and Blogger API enablement. Ensure the Google account associated with the refresh token has permission to publish to the target blog.

## A Blogger request times out

Do not blindly rerun a live job. Blogger may have accepted a create request even if the response was lost. Inspect Blogger for the exact article title before retrying. The next workflow run checks existing titles before creating a new post.

## Workflow schedule did not start

GitHub scheduled workflows use UTC, require the workflow to exist on the default branch, and can be delayed during periods of high load. Use manual dispatch for immediate testing.
