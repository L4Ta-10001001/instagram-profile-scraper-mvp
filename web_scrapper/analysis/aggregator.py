"""Aggregation functions for engagement analysis — pure pandas, no I/O."""
from __future__ import annotations
import pandas as pd
from collections import Counter
import ast


MEDIA_TYPE_LABELS = {1: "Photo", 2: "Video", 8: "Carousel"}


def by_media_type(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute mean raw_engagement and post count grouped by media_type.
    Returns DataFrame with columns: media_type_label, post_count, mean_engagement, mean_res
    """
    grouped = df.groupby("media_type").agg(
        post_count=("pk", "count"),
        mean_engagement=("raw_engagement", "mean"),
        mean_res=("res", "mean"),
    ).reset_index()
    grouped["media_type_label"] = grouped["media_type"].map(MEDIA_TYPE_LABELS).fillna("Unknown")
    return grouped[["media_type_label", "post_count", "mean_engagement", "mean_res"]]


def by_hour(df: pd.DataFrame) -> pd.DataFrame:
    """
    Count posts and mean engagement by hour of day (0-23).
    Returns DataFrame with columns: hour_of_day, post_count, mean_engagement
    """
    return df.groupby("hour_of_day").agg(
        post_count=("pk", "count"),
        mean_engagement=("raw_engagement", "mean"),
    ).reset_index()


def by_day(df: pd.DataFrame) -> pd.DataFrame:
    """
    Count posts by calendar day (date).
    Returns DataFrame with columns: date, post_count
    """
    df = df.copy()
    if df["taken_at"].dtype == object:
        df["taken_at"] = pd.to_datetime(df["taken_at"], utc=True)
    df["date"] = df["taken_at"].dt.date
    return df.groupby("date").agg(post_count=("pk", "count")).reset_index()


def top_authors(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """
    Top N authors by total raw_engagement.
    Returns DataFrame with columns: username, total_engagement, post_count
    """
    return (
        df.groupby("username")
        .agg(
            total_engagement=("raw_engagement", "sum"),
            post_count=("pk", "count"),
        )
        .reset_index()
        .sort_values("total_engagement", ascending=False)
        .head(n)
    )


def top_cooccurring_hashtags(df: pd.DataFrame, exclude_hashtag: str = "", n: int = 20) -> pd.DataFrame:
    """
    Top N co-occurring hashtags across all captions.
    Excludes the primary search hashtag.
    Returns DataFrame with columns: hashtag, count
    """
    counter: Counter = Counter()
    exclude = exclude_hashtag.lower().lstrip("#")

    for tags in df["hashtags"]:
        # tags may be a list or a string repr of a list
        if isinstance(tags, str):
            try:
                tags = ast.literal_eval(tags)
            except Exception:
                continue
        for tag in tags:
            if tag.lower() != exclude:
                counter[tag.lower()] += 1

    top = counter.most_common(n)
    return pd.DataFrame(top, columns=["hashtag", "count"])
