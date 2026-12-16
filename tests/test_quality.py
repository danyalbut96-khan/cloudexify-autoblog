from autoblog.quality import validate_article


def config():
    return {"content": {"categories": ["Guides"], "min_words": 100,
                        "max_words": 500, "min_headings": 1},
            "quality": {"reject_duplicate_titles": True}}


def article():
    body = "<h2>Overview</h2>" + "<p>" + ("Useful information " * 60) + "</p>"
    return {"title": "A useful guide", "description": "A concise description",
            "category": "Guides", "body_html": body}


def test_valid_article_passes():
    assert validate_article(article(), config()) == []


def test_duplicate_title_is_rejected():
    assert "An article with this exact title already exists." in validate_article(
        article(), config(), {"a useful guide"})


def test_script_tag_is_rejected():
    item = article()
    item["body_html"] += "<script>alert(1)</script>"
    assert any("Unsupported HTML tag" in error for error in validate_article(item, config()))


def test_unclosed_html_element_is_rejected():
    item = article()
    item["body_html"] = "<h2>Overview</h2><p>" + ("Useful information " * 60)
    assert any("unclosed tags" in error for error in validate_article(item, config()))


def test_mismatched_html_nesting_is_rejected():
    item = article()
    item["body_html"] = "<h2>Overview</p><p>" + ("Useful information " * 60) + "</p>"
    assert any("Malformed HTML nesting" in error for error in validate_article(item, config()))


def test_duplicate_html_attributes_are_rejected():
    item = article()
    item["body_html"] = '<h2>Overview</h2><a href="https://example.com" href="https://evil.example">link</a><p>' + ("Useful information " * 60) + "</p>"
    assert any("Duplicate attributes" in error for error in validate_article(item, config()))


def test_non_string_article_fields_are_rejected():
    item = article()
    item["title"] = ["not", "a", "string"]
    assert any("title" in error for error in validate_article(item, config()))
