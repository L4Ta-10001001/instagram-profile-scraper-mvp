"""HTML report assembler — combines all plotly figures into one self-contained file."""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.io as pio

from web_scrapper.analysis.aggregator import (
    by_media_type,
    by_hour,
    by_day,
    top_authors,
    top_cooccurring_hashtags,
)
from web_scrapper.visualization.charts import (
    chart_res_distribution,
    chart_engagement_by_type,
    chart_frequency_timeseries,
    chart_hour_heatmap,
    chart_top_authors,
    chart_cooccurrence,
    chart_likes_vs_comments,
)


def _metadata_html(hashtag: str, df: pd.DataFrame) -> str:
    """Generate metadata header HTML block."""
    post_count = len(df)
    taken_at = pd.to_datetime(df["taken_at"], utc=True)
    date_min = taken_at.min().strftime("%Y-%m-%d")
    date_max = taken_at.max().strftime("%Y-%m-%d")
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    return f"""
    <div style="font-family: sans-serif; padding: 20px; background: #f8f9fa; border-radius: 8px; margin-bottom: 20px;">
        <h1 style="color: #333;">📊 Instagram Engagement Report: <code>#{hashtag}</code></h1>
        <table style="border-collapse: collapse; width: 100%;">
            <tr><td style="padding: 6px 12px; font-weight: bold;">Hashtag</td><td>#{hashtag}</td></tr>
            <tr><td style="padding: 6px 12px; font-weight: bold;">Posts Analyzed</td><td>{post_count}</td></tr>
            <tr><td style="padding: 6px 12px; font-weight: bold;">Date Range</td><td>{date_min} → {date_max}</td></tr>
            <tr><td style="padding: 6px 12px; font-weight: bold;">Generated</td><td>{generated_at}</td></tr>
        </table>
    </div>
    """


def assemble_html(
    df: pd.DataFrame,
    hashtag: str,
    output_path: Path,
) -> Path:
    """
    Generate a self-contained HTML dashboard from an enriched DataFrame.

    All plotly charts are embedded inline (no CDN required).
    Returns the path to the written HTML file.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Compute aggregations
    by_type_df = by_media_type(df)
    by_hour_df = by_hour(df)
    by_day_df = by_day(df)
    top_authors_df = top_authors(df)
    cooccurrence_df = top_cooccurring_hashtags(df, exclude_hashtag=hashtag)

    # Build figures
    figures: list[tuple[str, go.Figure]] = [
        ("res-distribution", chart_res_distribution(df)),
        ("engagement-by-type", chart_engagement_by_type(by_type_df)),
        ("frequency-timeseries", chart_frequency_timeseries(by_day_df)),
        ("hour-heatmap", chart_hour_heatmap(by_hour_df)),
        ("top-authors", chart_top_authors(top_authors_df)),
        ("cooccurrence", chart_cooccurrence(cooccurrence_df)),
        ("likes-vs-comments", chart_likes_vs_comments(df)),
    ]

    # Convert each figure to HTML div (inline JS, no CDN)
    # First figure includes plotly.js bundle, rest reuse it
    charts_html_parts = []
    for i, (chart_id, fig) in enumerate(figures):
        include_js = (i == 0)  # embed plotly.js only once
        div_html = pio.to_html(
            fig,
            full_html=False,
            include_plotlyjs=include_js,
            div_id=chart_id,
        )
        charts_html_parts.append(f'<div id="section-{chart_id}" style="margin-bottom: 32px;">{div_html}</div>')

    charts_html = "\n".join(charts_html_parts)
    metadata_html = _metadata_html(hashtag, df)

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Instagram Engagement Report: #{hashtag}</title>
    <style>
        body {{ font-family: sans-serif; margin: 0; padding: 20px; background: #fff; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
    </style>
</head>
<body>
    <div class="container">
        {metadata_html}
        {charts_html}
    </div>
</body>
</html>"""

    output_path.write_text(full_html, encoding="utf-8")
    return output_path
