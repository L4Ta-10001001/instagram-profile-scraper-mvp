"""Smoke tests for visualization/report.py — verifies HTML output structure."""
from pathlib import Path
from web_scrapper.analysis.metrics import enrich_dataframe
from web_scrapper.visualization.report import assemble_html


def test_html_file_is_created(sample_dataframe, tmp_path):
    """assemble_html must create an HTML file at the given path."""
    df = enrich_dataframe(sample_dataframe)
    output = tmp_path / "report.html"
    result_path = assemble_html(df=df, hashtag="testhashtag", output_path=output)
    assert result_path.exists()
    assert result_path.stat().st_size > 0


def test_html_contains_all_chart_sections(sample_dataframe, tmp_path):
    """Generated HTML must contain all expected chart section div IDs."""
    df = enrich_dataframe(sample_dataframe)
    output = tmp_path / "report.html"
    assemble_html(df=df, hashtag="testhashtag", output_path=output)
    content = output.read_text(encoding="utf-8")

    expected_sections = [
        "section-res-distribution",
        "section-engagement-by-type",
        "section-frequency-timeseries",
        "section-hour-heatmap",
        "section-top-authors",
        "section-cooccurrence",
        "section-likes-vs-comments",
    ]
    for section_id in expected_sections:
        assert section_id in content, f"Missing section: {section_id}"


def test_html_contains_hashtag_in_metadata(sample_dataframe, tmp_path):
    """HTML metadata header must reference the analyzed hashtag."""
    df = enrich_dataframe(sample_dataframe)
    output = tmp_path / "report.html"
    assemble_html(df=df, hashtag="testhashtag", output_path=output)
    content = output.read_text(encoding="utf-8")
    assert "testhashtag" in content


def test_html_is_offline_capable(sample_dataframe, tmp_path):
    """HTML must not load plotly from an external CDN via <script src=...>."""
    df = enrich_dataframe(sample_dataframe)
    output = tmp_path / "report.html"
    assemble_html(df=df, hashtag="testhashtag", output_path=output)
    content = output.read_text(encoding="utf-8")

    # The plotly bundle contains internal references to cdn.plot.ly as a string
    # inside its minified JS — that's fine. What we forbid is a <script src=> tag
    # loading plotly from an external host.
    import re
    external_script = re.search(
        r'<script[^>]+src=["\']https?://(cdn\.plot\.ly|cdn\.jsdelivr|unpkg\.com|cdnjs\.cloudflare)[^>]+>',
        content,
    )
    assert external_script is None, "HTML loads plotly from external CDN via <script src>"


def test_html_returns_correct_path(sample_dataframe, tmp_path):
    """assemble_html must return the path it wrote to."""
    df = enrich_dataframe(sample_dataframe)
    output = tmp_path / "my_report.html"
    result = assemble_html(df=df, hashtag="testhashtag", output_path=output)
    assert result == output
