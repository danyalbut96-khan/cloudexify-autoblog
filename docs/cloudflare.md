# Cloudflare integrations

Cloudflare is optional. Core RSS research, Gemini generation, validation and Blogger publishing do not require a Cloudflare account.

## Workers AI image generation

1. Open the Cloudflare dashboard and select your account.
2. Enable Workers AI for the account.
3. Create an API token with the minimum Workers AI permission required to run inference for your account. Cloudflare changes dashboard labels over time; verify the current permission scope before issuing the token.
4. Add `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN` to your local `.env` or GitHub Actions Secrets/Variables.
5. Set `images.mode: cloudflare` in `config/settings.yml`.
6. Optionally set `CF_IMAGE_MODEL`; the default configured model is `@cf/black-forest-labs/flux-2-dev`.
7. Run a dry-run first. Generated images are saved in `out/`.

Workers AI image generation may incur usage charges or be subject to account limits. Check current model availability, input format, pricing and limits in Cloudflare documentation.

## Cloudflare R2 for live article images

A local preview can keep its image file in `out/`. A live Blogger article needs a stable public image URL, so configure R2:

1. Create an R2 bucket in Cloudflare.
2. Create an R2 API token with object read/write permissions scoped to that bucket.
3. Copy its S3-compatible access key ID and secret access key.
4. Configure a public bucket URL or custom domain with HTTPS.
5. Set `CLOUDFLARE_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET_NAME` and `R2_PUBLIC_BASE_URL`.
6. Install `python -m pip install "cloudexify-autoblog[cloudflare]"`.
7. Run a dry-run, then test with a Blogger draft.

The application uploads to an article-specific object key, checks the object in R2 and verifies that the public URL returns the uploaded image bytes. Keep R2 credentials private. A public URL makes the object readable by anyone who has the link.

## GitHub Actions configuration

Put tokens and access keys in **Secrets**. Put account IDs, model names, bucket names and public base URLs in **Variables**. The workflow maps these values to the environment automatically.

## Not required

If `images.mode: none`, do not create Workers AI tokens, R2 buckets or Cloudflare credentials.
