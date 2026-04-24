"""Plotly chart builders — one function per chart, returns go.Figure."""
from __future__ import annotations
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def chart_res_distribution(df: pd.DataFrame) -> go.Figure:
    """Box plot of RES distribution by media type."""
    media_labels = {1: "Photo", 2: "Video", 8: "Carousel"}
    df = df.copy()
    df["media_label"] = df["media_type"].map(media_labels).fillna("Unknown")
    fig = px.box(
        df,
        x="media_label",
        y="res",
        color="media_label",
        title="Relative Engagement Score (RES) by Content Type",
        labels={"res": "RES", "media_label": "Content Type"},
    )
    fig.add_hline(y=1.0, line_dash="dash", line_color="gray", annotation_text="Average (RES=1.0)")
    return fig


def chart_engagement_by_type(by_type_df: pd.DataFrame) -> go.Figure:
    """Bar chart of mean engagement by content type."""
    fig = px.bar(
        by_type_df,
        x="media_type_label",
        y="mean_engagement",
        color="media_type_label",
        text="post_count",
        title="Mean Engagement by Content Type",
        labels={"mean_engagement": "Mean Engagement", "media_type_label": "Content Type"},
    )
    fig.update_traces(texttemplate="%{text} posts", textposition="outside")
    return fig


def chart_frequency_timeseries(by_day_df: pd.DataFrame) -> go.Figure:
    """Line chart of post frequency over time."""
    fig = px.line(
        by_day_df,
        x="date",
        y="post_count",
        title="Post Frequency Over Time",
        labels={"post_count": "Posts per Day", "date": "Date"},
        markers=True,
    )
    return fig


def chart_hour_heatmap(by_hour_df: pd.DataFrame) -> go.Figure:
    """Bar chart of post distribution by hour of day."""
    fig = px.bar(
        by_hour_df,
        x="hour_of_day",
        y="post_count",
        color="mean_engagement",
        title="Post Distribution by Hour of Day",
        labels={"hour_of_day": "Hour (UTC)", "post_count": "Post Count", "mean_engagement": "Mean Engagement"},
        color_continuous_scale="Blues",
    )
    fig.update_xaxes(tickmode="linear", dtick=1)
    return fig


def chart_top_authors(top_authors_df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart of top authors by total engagement."""
    fig = px.bar(
        top_authors_df.sort_values("total_engagement"),
        x="total_engagement",
        y="username",
        orientation="h",
        color="post_count",
        title="Top Authors by Total Engagement",
        labels={"total_engagement": "Total Engagement", "username": "Author", "post_count": "Posts"},
        color_continuous_scale="Viridis",
    )
    return fig


def chart_cooccurrence(cooccurrence_df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart of top co-occurring hashtags."""
    fig = px.bar(
        cooccurrence_df.sort_values("count"),
        x="count",
        y="hashtag",
        orientation="h",
        title="Top 20 Co-occurring Hashtags",
        labels={"count": "Occurrences", "hashtag": "Hashtag"},
        color="count",
        color_continuous_scale="Teal",
    )
    return fig


def chart_likes_vs_comments(df: pd.DataFrame) -> go.Figure:
    """Scatter plot of likes vs comments, colored by media type."""
    media_labels = {1: "Photo", 2: "Video", 8: "Carousel"}
    df = df.copy()
    df["media_label"] = df["media_type"].map(media_labels).fillna("Unknown")
    fig = px.scatter(
        df,
        x="like_count",
        y="comment_count",
        color="media_label",
        hover_data=["username", "shortcode", "res"],
        title="Likes vs Comments",
        labels={"like_count": "Likes", "comment_count": "Comments", "media_label": "Content Type"},
        opacity=0.7,
    )
    return fig
