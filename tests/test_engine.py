from instagram_agent_mcp import engine

def test_hook_score_is_bounded():
    result = engine.score_hook("I lost $5,000 because of one mistake")
    assert 0 <= result["score"] <= 100
    assert result["word_count"] > 0

def test_caption_preview_and_hashtags():
    result = engine.lint_caption("A useful caption #one #two", ["useful"])
    assert result["feed_preview_125_chars"].startswith("A useful")
    assert result["hashtag_count"] == 2
    assert result["checks"]["keywords"]["pass"]

def test_humanizer_removes_zero_width_and_normalizes_dash():
    result = engine.humanize_text("A\u200b test — works…")
    assert "\u200b" not in result["text"]
    assert "—" not in result["text"]
    assert result["removed_invisible_characters"] >= 1

def test_beats_validate_and_return_order():
    result = engine.build_beats("First line\nSecond line\nFinal CTA", 30, 150)
    assert [x["role"] for x in result["beats"]] == ["HOOK", "MID", "CTA"]

def test_profile_scoring():
    result = engine.validate_profile_scores({"search_name_field": 10, "bio_first_line": 8})
    assert result["score"] == 18
    assert len(result["unscored_items"]) == 10
