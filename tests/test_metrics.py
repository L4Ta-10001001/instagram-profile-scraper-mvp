"""Unit tests for analysis/metrics.py — uses sample_dataframe fixture from conftest."""
import pandas as pd
from web_scrapper.analysis.metrics import (
    compute_raw_engagement,
    compute_res,
    flag_hidden_likes,
    enrich_dataframe,
)


class TestComputeRawEngagement:
    def test_normal(self, sample_dataframe):
        result = compute_raw_engagement(sample_dataframe)
        assert result.iloc[0] == 110   # 100 likes + 10 comments
        assert result.iloc[1] == 220   # 200 likes + 20 comments

    def test_all_zeros(self):
        df = pd.DataFrame([{"like_count": 0, "comment_count": 0}])
        assert compute_raw_engagement(df).iloc[0] == 0


class TestComputeRes:
    def test_normal(self, sample_dataframe):
        # mean raw = (110+220+55+3+330)/5 = 143.6
        res = compute_res(sample_dataframe)
        assert res.dtype == float
        assert (res >= 0).all()
        # post with highest raw_engagement (330) must have RES > 1.0
        assert res.iloc[4] > 1.0
        # post with lowest raw_engagement (3) must have RES < 1.0
        assert res.iloc[3] < 1.0

    def test_empty_dataframe(self):
        df = pd.DataFrame(columns=["like_count", "comment_count"])
        result = compute_res(df)
        assert result.empty

    def test_all_zeros_no_division_error(self):
        df = pd.DataFrame([
            {"like_count": 0, "comment_count": 0},
            {"like_count": 0, "comment_count": 0},
        ])
        result = compute_res(df)
        assert (result == 0.0).all()


class TestFlagHiddenLikes:
    def test_flags_zero_likes(self, sample_dataframe):
        flags = flag_hidden_likes(sample_dataframe)
        # Post at index 3 has like_count=0 → True
        assert flags.iloc[3] is True or flags.iloc[3] == True
        # Post at index 0 has like_count=100 → False
        assert flags.iloc[0] is False or flags.iloc[0] == False

    def test_none_hidden(self):
        df = pd.DataFrame([{"like_count": 10}, {"like_count": 5}])
        assert flag_hidden_likes(df).sum() == 0

    def test_all_hidden(self):
        df = pd.DataFrame([{"like_count": 0}, {"like_count": 0}])
        assert flag_hidden_likes(df).all()


class TestEnrichDataframe:
    def test_adds_computed_columns(self, sample_dataframe):
        enriched = enrich_dataframe(sample_dataframe)
        for col in ("raw_engagement", "res", "potentially_hidden_likes", "hour_of_day", "day_of_week"):
            assert col in enriched.columns

    def test_does_not_mutate_input(self, sample_dataframe):
        original_cols = set(sample_dataframe.columns)
        enrich_dataframe(sample_dataframe)
        assert set(sample_dataframe.columns) == original_cols

    def test_hour_of_day_range(self, sample_dataframe):
        enriched = enrich_dataframe(sample_dataframe)
        assert (enriched["hour_of_day"] >= 0).all()
        assert (enriched["hour_of_day"] <= 23).all()

    def test_day_of_week_valid(self, sample_dataframe):
        enriched = enrich_dataframe(sample_dataframe)
        valid_days = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"}
        assert set(enriched["day_of_week"].unique()).issubset(valid_days)
