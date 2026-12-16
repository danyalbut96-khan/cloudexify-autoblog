# Wikimedia Commons image sourcing

Wikimedia Commons is an optional, no-API-key image source. It can be selected instead of generated Cloudflare cover art.

## Enable it

Set the image mode in the setup wizard or in config/settings.yml:

    images:
      mode: wikimedia
      insert_in_article: true

No additional Python extra is required; the Commons API uses the base requests dependency.

## Selection and attribution

AutoBlog searches Commons using the article title and publication niche. It accepts raster images with public-domain, CC0, CC BY or CC BY-SA licensing, and excludes non-commercial and no-derivatives licenses. Unsupported formats and non-HTTPS upload URLs are skipped.

When an image is selected, AutoBlog inserts the image and visible attribution into the article, including the Commons file page, creator/credit and license link. It also writes a JSON attribution record to out/<article-slug>-image-attribution.json.

If no acceptable image is found, the run stops before publishing. Choose a more specific topic or set images.mode to none. Wikimedia images are referenced from Wikimedia's public HTTPS image URL; they are not copied to Cloudflare R2.

## Licensing responsibility

The automated filter is a convenience, not legal advice or a substitute for checking the file page. Review the exact file page and license before publishing, especially for commercial use, attribution wording and ShareAlike obligations. The image's license and availability may change independently of AutoBlog.
