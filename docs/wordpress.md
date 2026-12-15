# WordPress publishing

AutoBlog can publish through the WordPress REST API using a dedicated WordPress user and an Application Password. Blogger remains the default adapter.

## 1. Prepare WordPress

1. Use a WordPress site with HTTPS and the REST API enabled.
2. Create a dedicated user with the Editor role (or the minimum role that can create posts).
3. Open that user's profile and create an Application Password. Copy it immediately.
4. Find category IDs from:

       https://YOUR-SITE.example/wp-json/wp/v2/categories?per_page=100

Do not use the user's normal WordPress login password.

## 2. Configure AutoBlog

Set the platform and category IDs in config/settings.yml:

    publishing:
      platform: wordpress
      wordpress:
        category_ids:
          Guides: 3
          News: 5
          Analysis: 8
        tag_ids: {}

Every category in content.categories must have a matching WordPress category ID. Tag IDs are optional; only configured tags are sent to WordPress.

Add these values to the local .env file or GitHub Actions Variables/Secrets:

- WORDPRESS_SITE_URL — HTTPS site URL, without /wp-json.
- WORDPRESS_USERNAME — dedicated WordPress username.
- WORDPRESS_APP_PASSWORD — Application Password (Secret).

For GitHub Actions, use Variables for the site URL and username and a Secret for the Application Password.

## 3. Test safely

Keep app.publish_mode set to draft. Run a dry-run first, then run a real draft and verify it in WordPress → Posts. Change publish_mode to live only after checking the draft.

The adapter checks for an existing post with the same slug before creating a new post. It does not automatically retry an ambiguous post-creation request.

## Notes

- Category IDs are site-specific; do not reuse IDs from another WordPress site.
- If a category is missing from the mapping, the quality/publishing flow stops rather than silently assigning the wrong category.
- Wikimedia Commons images and Cloudflare/R2 image workflows are compatible with WordPress posts.
