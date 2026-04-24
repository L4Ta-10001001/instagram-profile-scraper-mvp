"""Engagement metrics computation — pure functions, no I/O."""
from __future__ import annotations
import pandas as pd


def compute_raw_engagement(df: pd.DataFrame) -> pd.Series:
    """
    Compute raw engagement = like_count + comment_count per post.
    Returns a Series aligned with df index.
    """
    return df["like_count"] + df["comment_count"]


def compute_res(df: pd.DataFrame) -> pd.Series:
    """
    Compute Relative Engagement Score (RES) for each post.

    RES = raw_engagement / mean(raw_engagement) in the dataset.
    Posts above mean have RES > 1.0, below have RES < 1.0.

    Edge cases:
    - Empty DataFrame: returns empty Series
    - All engagements are 0: returns Series of 0.0 (avoid division by zero)
    """
    if df.empty:
        return pd.Series(dtype=float)

    raw = compute_raw_engagement(df)
    mean_eng = raw.mean()

    if mean_eng == 0:
        return pd.Series(0.0, index=df.index)

    return raw / mean_eng


def flag_hidden_likes(df: pd.DataFrame) -> pd.Series:
    """
    Flag posts where like_count == 0 as potentially having hidden likes.
    Returns a boolean Series.
    """
    return df["like_count"] == 0


def enrich_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add computed columns to the DataFrame:
    - raw_engagement
    - res
    - potentially_hidden_likes
    - hour_of_day (int 0-23)
    - day_of_week (str: Monday, Tuesday, ...)

    Returns a new DataFrame (does not mutate input).
    """
    df = df.copy()
    df["raw_engagement"] = compute_raw_engagement(df)
    df["res"] = compute_res(df)
    df["potentially_hidden_likes"] = flag_hidden_likes(df)

    # Always ensure taken_at is parsed as datetime (pandas 3.x safe)
    df["taken_at"] = pd.to_datetime(df["taken_at"], utc=True, errors="coerce")

    df["hour_of_day"] = df["taken_at"].dt.hour
    df["day_of_week"] = df["taken_at"].dt.day_name()

    return df
