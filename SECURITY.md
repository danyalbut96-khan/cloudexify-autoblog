# Security Policy

## Reporting a vulnerability

Please do not disclose credentials, refresh tokens, API keys, or exploitable vulnerabilities in public issues. Use GitHub's private vulnerability reporting feature if enabled, or contact the maintainers privately.

## Secret handling

- Store credentials in GitHub Actions Secrets.
- Keep `.env`, local configuration and state files out of version control.
- Use least-privilege credentials.
- Do not print environment variables or provider responses containing secrets.
- Rotate credentials immediately if exposure is suspected.

## Workflow security

Workflows use explicit token permissions and should not run privileged publishing jobs on untrusted pull-request code. Review third-party actions and pin them to full commit SHAs before using this project in a high-trust production environment.
