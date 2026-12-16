from autoblog.content.generator import build_prompt


def test_prompt_uses_publication_and_editorial_selections():
    cfg = {
        "app": {"name": "Demo Journal", "niche": "Technology", "audience": "Developers",
                "language": "English", "timezone": "Asia/Karachi"},
        "content": {"tone": "Direct", "article_type": "analysis", "categories": ["Guides", "Analysis"],
                    "default_category": "Guides", "min_words": 800, "max_words": 1200,
                    "min_headings": 4, "system_instructions": "No fabricated claims."},
    }
    prompt = build_prompt(cfg, "A sample topic")
    assert "Timezone context: Asia/Karachi" in prompt
    assert "Article type: analysis" in prompt
    assert "Prefer the configured default category" in prompt
    assert "800–1200 words" in prompt
    assert "at least\n4 H2 headings" in prompt
