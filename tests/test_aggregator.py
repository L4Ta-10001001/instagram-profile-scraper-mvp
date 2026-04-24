"""Unit tests for analysis/aggregator.py — uses sample_dataframe fixture."""
import pytest
import pandas as pd
from web_scrapper.analysis.metrics import enrich_dataframe
from web_scrapper.analysis.aggregator import (
    by_media_type,
    by_hour,
    by_day,
    top_authors,
    top_cooccurring_hashtags,
)


@pytest.fixture
def enriched_df(sample_dataframe):
    """Enrich the sample_dataframe for aggregation tests."""
    return enrich_dataframe(sample_dataframe)


class TestByMediaType:
    def test_returns_expected_columns(self, enriched_df):
        result = by_media_type(enriched_df)
        assert "media_type_label" in result.columns
        assert "mean_engagement" in result.columns
        assert "post_count" in result.columns
        assert "mean_res" in result.columns

    def test_contains_all_types_from_fixture(self, enriched_df):
        # sample_dataframe has Photo (1), Video (2), Carousel (8)
        result = by_media_type(enriched_df)
        labels = result["media_type_label"].tolist()
        assert "Photo" in labels
        assert "Video" in labels
        assert "Carousel" in labels

    def test_single_type(self):
        df = enrich_dataframe(pd.DataFrame([
            {
                "pk": "1", "taken_at": "2024-01-15T10:00:00",
                "media_type": 1, "like_count": 100, "comment_count": 10,
                "hashtags": [], "mentions": [],
            },
        ]))
        result = by_media_type(df)
        assert len(result) == 1
        assert result.iloc[0]["media_type_label"] == "Photo"


class TestByHour:
    def test_returns_expected_columns(self, enriched_df):
        result = by_hour(enriched_df)
        assert "hour_of_day" in result.columns
        assert "post_count" in result.columns
        assert "mean_engagement" in result.columns

    def test_hour_range_valid(self, enriched_df):
        result = by_hour(enriched_df)
        assert (result["hour_of_day"] >= 0).all()
        assert (result["hour_of_day"] <= 23).all()

    def test_total_posts_preserved(self, enriched_df):
        result = by_hour(enriched_df)
        assert result["post_count"].sum() == len(enriched_df)


class TestByDay:
    def test_returns_expected_columns(self, enriched_df):
        result = by_day(enriched_df)
        assert "date" in result.columns
        assert "post_count" in result.columns

    def test_total_posts_preserved(self, enriched_df):
        result = by_day(enriched_df)
        assert result["post_count"].sum() == len(enriched_df)


class TestTopAuthors:
    def test_ordered_by_engagement_desc(self, enriched_df):
        result = top_authors(enriched_df, n=10)
        assert "username" in result.columns
        assert "total_engagement" in result.columns
        # user_b has posts 2 (220) + 5 (330) = 550 → highest
        assert result.iloc[0]["username"] == "user_b"

    def test_respects_n_limit(self, enriched_df):
        result = top_authors(enriched_df, n=2)
        assert len(result) <= 2

    def test_post_count_correct(self, enriched_df):
        result = top_authors(enriched_df, n=10)
        user_b = result[result["username"] == "user_b"].iloc[0]
        assert user_b["post_count"] == 2


class TestTopCooccurringHashtags:
    def test_excludes_primary_hashtag(self, enriched_df):
        result = top_cooccurring_hashtags(enriched_df, exclude_hashtag="python", n=20)
        assert "python" not in result["hashtag"].tolist()

    def test_counts_correctly(self, enriched_df):
        result = top_cooccurring_hashtags(enriched_df, exclude_hashtag="", n=20)
        # "coding" appears in posts 1 and 3 → count >= 2
        coding_row = result[result["hashtag"] == "coding"]
        assert not coding_row.empty
        assert coding_row.iloc[0]["count"] >= 2

    def test_empty_hashtags(self):
        df = enrich_dataframe(pd.DataFrame([
            {
                "pk": "1", "taken_at": "2024-01-15T10:00:00",
                "media_type": 1, "like_count": 10, "comment_count": 1,
                "hashtags": [], "mentions": [],
            },
        ]))
        result = top_cooccurring_hashtags(df, n=20)
        assert result.empty
