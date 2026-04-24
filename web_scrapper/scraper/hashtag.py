"""Hashtag scraping with pagination, rate-limit protection, and .jsonl storage."""
from __future__ import annotations

import json
import logging
import random
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from instagrapi import Client
from instagrapi.exceptions import ClientError, PleaseWaitFewMinutes
from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn, TimeElapsedColumn

from web_scrapper.analysis.parser import extract_hashtags, extract_mentions
from web_scrapper.scraper.models import PostRecord

logger = logging.getLogger(__name__)


def _media_to_record(media) -> PostRecord:
    """Convert an instagrapi Media object to a PostRecord."""
    caption = media.caption_text or ""
    location_name = None
    if media.location:
        location_name = getattr(media.location, "name", None)

    return PostRecord(
        pk=str(media.pk),
        shortcode=media.code,
        taken_at=media.taken_at,
        media_type=media.media_type,
        like_count=media.like_count or 0,
        comment_count=media.comment_count or 0,
        view_count=getattr(media, "view_count", None),
        caption_text=caption,
        location=location_name,
        username=media.user.username,
        hashtags=extract_hashtags(caption),
        mentions=extract_mentions(caption),
    )


def scrape_hashtag(
    client: Client,
    hashtag: str,
    amount: int = 200,
    delay_min: float = 1.5,
    delay_max: float = 4.0,
    output_dir: Path = Path("data/raw"),
) -> Path:
    """
    Scrape up to `amount` recent posts for a hashtag and save as .jsonl.

    Saves partial results if rate limit is hit.
    Returns the path to the written .jsonl file.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    output_path = output_dir / f"{hashtag}_{timestamp}.jsonl"

    records: list[PostRecord] = []
    fetched = 0

    with Progress(
        SpinnerColumn(),
        TextColumn(f"[bold blue]Scraping #{hashtag}...", markup=True),
        BarColumn(),
        TextColumn("{task.completed}/{task.total} posts"),
        TimeElapsedColumn(),
    ) as progress:
        task = progress.add_task("scraping", total=amount)

        try:
            medias = client.hashtag_medias_recent(hashtag, amount=amount)
            for media in medias:
                try:
                    record = _media_to_record(media)
                    records.append(record)
                    fetched += 1
                    progress.update(task, advance=1)

                    # Randomized delay between posts
                    sleep_time = random.uniform(delay_min, delay_max)
                    time.sleep(sleep_time)

                    if fetched >= amount:
                        break

                except PleaseWaitFewMinutes:
                    logger.warning(
                        "Rate limit hit after %d posts. Saving partial results.", fetched
                    )
                    break
                except ClientError as e:
                    logger.warning("Skipping post due to error: %s", e)
                    continue

        except PleaseWaitFewMinutes:
            logger.warning(
                "Rate limit hit during hashtag fetch. Saving %d partial results.", fetched
            )
        except Exception as e:
            logger.error("Unexpected error during scraping: %s", e)
            if not records:
                raise

    if not records:
        logger.warning("No posts found for hashtag: #%s", hashtag)
        output_path.write_text("")
        return output_path

    # Write .jsonl — one JSON per line
    with output_path.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(record.model_dump_json() + "\n")

    logger.info("Saved %d posts to %s", len(records), output_path)
    return output_path
