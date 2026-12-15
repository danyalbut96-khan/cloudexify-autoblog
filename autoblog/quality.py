from __future__ import annotations

import html.parser
import re
import urllib.parse


ALLOWED_TAGS = {"p", "h2", "h3", "ul", "ol", "li", "blockquote", "strong", "em", "a", "br", "img"}


class _TextExtractor(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag not in ALLOWED_TAGS:
            raise ValueError(f"Unsupported HTML tag: <{tag}>")
        attributes = dict(attrs)
        if tag == "a":
            if set(attributes) != {"href"}:
                raise ValueError("Links may contain only an href attribute.")
            parsed = urllib.parse.urlparse(attributes["href"])
            if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
                raise ValueError("Links must use valid HTTPS URLs.")
        elif tag == "img":
            if not {"src", "alt"}.issubset(attributes) or set(attributes) - {"src", "alt", "loading"}:
                raise ValueError("Images require src and alt; only loading is an optional extra attribute.")
            parsed = urllib.parse.urlparse(attributes["src"])
            if parsed.scheme:
                if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
                    raise ValueError("Image URLs must use HTTPS.")
            elif parsed.netloc or attributes["src"].startswith("/") or ".." in parsed.path.split("/"):
                raise ValueError("Local preview image paths must be relative and cannot traverse directories.")
            if attributes.get("loading", "lazy") != "lazy":
                raise ValueError("Images must use lazy loading.")
        elif attrs:
            raise ValueError(f"Attributes are not allowed on <{tag}>.")

    def handle_endtag(self, tag):
        if tag not in ALLOWED_TAGS or tag == "img":
            raise ValueError(f"Unsupported HTML closing tag: </{tag}>")

    def handle_data(self, data):
        self.parts.append(data)


def validate_article(article: dict, cfg: dict, existing_titles: set[str] | None = None) -> list[str]:
    errors: list[str] = []
    for key in ("title", "description", "category", "body_html"):
        if not str(article.get(key, "")).strip():
            errors.append(f"Missing required field: {key}")
    if errors:
        return errors
    if article["category"] not in cfg["content"]["categories"]:
        errors.append("Article category is not in the configured category list.")
    if len(article["description"]) > 160:
        errors.append("Search description exceeds 160 characters.")
    if len(article["title"]) > 120:
        errors.append("Title exceeds 120 characters.")
    parser = _TextExtractor()
    try:
        parser.feed(article["body_html"])
        parser.close()
    except ValueError as exc:
        errors.append(str(exc))
    text = " ".join(parser.parts)
    words = re.findall(r"\b[\w’'-]+\b", text)
    low, high = int(cfg["content"]["min_words"]), int(cfg["content"]["max_words"])
    if not low <= len(words) <= high:
        errors.append(f"Article has {len(words)} words; expected {low}–{high}.")
    headings = len(re.findall(r"<h2(?:\s|>)", article["body_html"], flags=re.IGNORECASE))
    if headings < int(cfg["content"].get("min_headings", 3)):
        errors.append(f"Article has {headings} H2 headings; expected at least {cfg['content'].get('min_headings', 3)}.")
    known = {item.strip().casefold() for item in (existing_titles or set())}
    if cfg.get("quality", {}).get("reject_duplicate_titles", True) and article["title"].strip().casefold() in known:
        errors.append("An article with this exact title already exists.")
    return errors
