"""Unit tests for analysis/parser.py — pure functions, no fixtures needed."""
from web_scrapper.analysis.parser import extract_hashtags, extract_mentions


class TestExtractHashtags:
    def test_normal_caption(self):
        caption = "Great post! #python #coding #tutorial"
        result = extract_hashtags(caption)
        assert result == ["python", "coding", "tutorial"]

    def test_empty_caption(self):
        assert extract_hashtags("") == []

    def test_no_hashtags(self):
        assert extract_hashtags("Just a normal caption with no tags") == []

    def test_hashtags_lowercased(self):
        result = extract_hashtags("#Python #CODING")
        assert result == ["python", "coding"]

    def test_hashtags_with_numbers(self):
        result = extract_hashtags("#python3 #web2")
        assert "python3" in result
        assert "web2" in result

    def test_special_chars_stopped_at_boundary(self):
        # \w stops at ! and ? so only the word part is captured
        result = extract_hashtags("#python! #coding?")
        assert "python" in result
        assert "coding" in result


class TestExtractMentions:
    def test_normal_caption(self):
        caption = "Thanks @user1 and @user2!"
        result = extract_mentions(caption)
        assert result == ["user1", "user2"]

    def test_empty_caption(self):
        assert extract_mentions("") == []

    def test_no_mentions(self):
        assert extract_mentions("No mentions here") == []

    def test_mentions_lowercased(self):
        result = extract_mentions("@UserOne @USERTWO")
        assert result == ["userone", "usertwo"]

    def test_mixed_hashtags_and_mentions(self):
        caption = "#python @coderX great content!"
        assert extract_hashtags(caption) == ["python"]
        assert extract_mentions(caption) == ["coderx"]
