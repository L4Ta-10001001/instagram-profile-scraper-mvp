"""MVP export utilities for assignment deliverables."""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any


def _format_first_comments(comments: list[dict[str, Any]]) -> str:
    """Flatten first comments into one human-readable string."""
    parts: list[str] = []
    for c in comments:
        user = c.get("username") or "unknown"
        text = (c.get("text") or "").replace("\n", " ").strip()
        parts.append(f"{user}: {text}")
    return " | ".join(parts)


def profile_json_to_csv(input_json: Path, output_csv: Path) -> Path:
    """Convert profile scrape JSON (list of posts) into flat CSV.

    Output columns:
    - post_owner
    - shortcode
    - taken_at
    - media_type
    - like_count
    - comment_count
    - caption_text
    - comments_sample
    """
    if not input_json.exists():
        raise FileNotFoundError(f"Input JSON not found: {input_json}")

    with input_json.open("r", encoding="utf-8") as fh:
        rows: list[dict[str, Any]] = json.load(fh)

    output_csv.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "post_owner",
        "shortcode",
        "taken_at",
        "media_type",
        "like_count",
        "comment_count",
        "caption_text",
        "comments_sample",
        "first_5_comments",
    ]

    with output_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()

        for row in rows:
            comments_sample = _format_first_comments(row.get("first_comments", []))
            writer.writerow(
                {
                    "post_owner": row.get("post_owner", ""),
                    "shortcode": row.get("shortcode", ""),
                    "taken_at": row.get("taken_at", ""),
                    "media_type": row.get("media_type", ""),
                    "like_count": row.get("like_count", 0),
                    "comment_count": row.get("comment_count", 0),
                    "caption_text": row.get("caption_text", ""),
                    "comments_sample": comments_sample,
                    "first_5_comments": comments_sample,
                }
            )

    return output_csv


def _clean_text(text: str, max_len: int = 160) -> str:
    """Normalize spaces/newlines and truncate for report-friendly output."""
    cleaned = re.sub(r"\s+", " ", (text or "")).strip()
    if len(cleaned) <= max_len:
        return cleaned
    return cleaned[: max_len - 1].rstrip() + "…"


def _strip_non_ascii(text: str) -> str:
    """Remove non-ASCII characters (emojis/symbols) for clean deliverables."""
    return (text or "").encode("ascii", errors="ignore").decode("ascii")


def profile_json_to_csv_clean(
    input_json: Path,
    output_csv: Path,
    caption_max_len: int = 140,
    ascii_only: bool = False,
) -> Path:
    """Convert profile JSON to cleaner CSV for academic reports.

    - Flattens first comments
    - Collapses whitespace/newlines
    - Truncates caption/comments for readability
    - Optional ASCII-only mode (removes emojis/special symbols)
    """
    if not input_json.exists():
        raise FileNotFoundError(f"Input JSON not found: {input_json}")

    with input_json.open("r", encoding="utf-8") as fh:
        rows: list[dict[str, Any]] = json.load(fh)

    output_csv.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "post_owner",
        "shortcode",
        "taken_at",
        "media_type",
        "like_count",
        "comment_count",
        "caption_text_clean",
        "comments_sample_clean",
        "first_5_comments_clean",
    ]

    with output_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()

        for row in rows:
            caption = _clean_text(str(row.get("caption_text", "")), max_len=caption_max_len)

            comments_joined = _format_first_comments(row.get("first_comments", []))
            comments_clean = _clean_text(comments_joined, max_len=caption_max_len)

            if ascii_only:
                caption = _strip_non_ascii(caption)
                comments_clean = _strip_non_ascii(comments_clean)

            writer.writerow(
                {
                    "post_owner": row.get("post_owner", ""),
                    "shortcode": row.get("shortcode", ""),
                    "taken_at": row.get("taken_at", ""),
                    "media_type": row.get("media_type", ""),
                    "like_count": row.get("like_count", 0),
                    "comment_count": row.get("comment_count", 0),
                    "caption_text_clean": caption,
                    "comments_sample_clean": comments_clean,
                    "first_5_comments_clean": comments_clean,
                }
            )

    return output_csv
