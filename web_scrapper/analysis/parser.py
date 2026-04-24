"""Caption parsing utilities — extract hashtags and mentions."""
from __future__ import annotations

import re


def extract_hashtags(caption: str) -> list[str]:
    """Extract hashtags from caption text (without the # symbol)."""
    return re.findall(r"#(\w+)", caption.lower())


def extract_mentions(caption: str) -> list[str]:
    """Extract mentions from caption text (without the @ symbol)."""
    return re.findall(r"@(\w+)", caption.lower())
