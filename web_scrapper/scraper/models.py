"""Data models for scraped Instagram posts."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class PostRecord(BaseModel):
    """Represents a single scraped Instagram post."""

    pk: str
    shortcode: str
    taken_at: datetime
    media_type: int = Field(..., description="1=Photo, 2=Video/Reel, 8=Carousel")
    like_count: int
    comment_count: int
    view_count: Optional[int] = None
    caption_text: str = ""
    location: Optional[str] = None
    username: str
    hashtags: list[str] = Field(default_factory=list)
    mentions: list[str] = Field(default_factory=list)

    @property
    def media_type_label(self) -> str:
        """Human-readable media type."""
        return {1: "Photo", 2: "Video", 8: "Carousel"}.get(self.media_type, "Unknown")
