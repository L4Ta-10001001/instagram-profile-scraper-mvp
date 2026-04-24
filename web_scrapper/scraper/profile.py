"""Profile-based scraping for assignment MVP.

Fetches recent posts from a public profile and captures:
- post metadata
- like_count
- first N comments
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from instagrapi import Client

logger = logging.getLogger(__name__)


def _comment_to_dict(comment: Any) -> dict[str, Any]:
    """Normalize an instagrapi Comment object to plain dict."""
    created = getattr(comment, "created_at_utc", None)
    if created is None:
        created_iso = None
    else:
        created_iso = created.isoformat() if hasattr(created, "isoformat") else str(created)

    user = getattr(comment, "user", None)
    username = getattr(user, "username", None) if user else None

    return {
        "pk": str(getattr(comment, "pk", "")),
        "text": getattr(comment, "text", ""),
        "username": username,
        "created_at": created_iso,
    }


def scrape_profile_recent_posts(
    client: Client,
    username: str,
    amount: int = 5,
    comments_per_post: int = 5,
    output_dir: Path = Path("data/raw"),
) -> Path:
    """Scrape recent posts from a public profile.

    Output format (JSON array):
    [
      {
        "shortcode": "...",
        "taken_at": "...",
        "media_type": 1,
        "like_count": 123,
        "comment_count": 45,
        "caption_text": "...",
        "post_owner": "...",
        "first_comments": [
          {"pk": "...", "text": "...", "username": "...", "created_at": "..."}
        ]
      }
    ]
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    output_path = output_dir / f"profile_{username}_{timestamp}.json"

    user_id = client.user_id_from_username(username)
    medias = client.user_medias(user_id, amount=amount)

    rows: list[dict[str, Any]] = []
    for media in medias:
        comments_data: list[dict[str, Any]] = []
        try:
            comments = client.media_comments(media.id, amount=comments_per_post)
            comments_data = [_comment_to_dict(c) for c in comments[:comments_per_post]]
        except Exception as exc:
            logger.warning("Could not fetch comments for %s: %s", getattr(media, "code", "unknown"), exc)

        taken_at = getattr(media, "taken_at", None)
        taken_at_iso = taken_at.isoformat() if hasattr(taken_at, "isoformat") else str(taken_at)
        owner = getattr(getattr(media, "user", None), "username", username)

        rows.append(
            {
                "shortcode": getattr(media, "code", ""),
                "taken_at": taken_at_iso,
                "media_type": getattr(media, "media_type", None),
                "like_count": int(getattr(media, "like_count", 0) or 0),
                "comment_count": int(getattr(media, "comment_count", 0) or 0),
                "caption_text": getattr(media, "caption_text", "") or "",
                "post_owner": owner,
                "first_comments": comments_data,
            }
        )

    with output_path.open("w", encoding="utf-8") as fh:
        json.dump(rows, fh, ensure_ascii=False, indent=2)

    logger.info("Saved %d posts from @%s to %s", len(rows), username, output_path)
    return output_path
