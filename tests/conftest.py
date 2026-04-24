"""Shared pytest fixtures."""
import pytest
import pandas as pd
from pathlib import Path

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def sample_posts_jsonl():
    """Path to sample posts fixture file."""
    return FIXTURES_DIR / "sample_posts.jsonl"


@pytest.fixture
def sample_dataframe():
    """Sample DataFrame with 5 mixed posts for unit tests."""
    return pd.DataFrame([
        {
            "pk": "1",
            "shortcode": "abc1",
            "taken_at": "2024-01-15T10:00:00",
            "media_type": 1,
            "like_count": 100,
            "comment_count": 10,
            "view_count": None,
            "caption_text": "#python #coding great post @user1",
            "location": None,
            "username": "user_a",
            "hashtags": ["python", "coding"],
            "mentions": ["user1"],
            "raw_engagement": 110,
        },
        {
            "pk": "2",
            "shortcode": "abc2",
            "taken_at": "2024-01-15T14:00:00",
            "media_type": 2,
            "like_count": 200,
            "comment_count": 20,
            "view_count": 1500,
            "caption_text": "#python #tutorial @user2",
            "location": "Buenos Aires",
            "username": "user_b",
            "hashtags": ["python", "tutorial"],
            "mentions": ["user2"],
            "raw_engagement": 220,
        },
        {
            "pk": "3",
            "shortcode": "abc3",
            "taken_at": "2024-01-16T09:00:00",
            "media_type": 8,
            "like_count": 50,
            "comment_count": 5,
            "view_count": None,
            "caption_text": "#coding",
            "location": None,
            "username": "user_a",
            "hashtags": ["coding"],
            "mentions": [],
            "raw_engagement": 55,
        },
        {
            "pk": "4",
            "shortcode": "abc4",
            "taken_at": "2024-01-16T20:00:00",
            "media_type": 1,
            "like_count": 0,
            "comment_count": 3,
            "view_count": None,
            "caption_text": "#python hidden likes post",
            "location": None,
            "username": "user_c",
            "hashtags": ["python"],
            "mentions": [],
            "raw_engagement": 3,
        },
        {
            "pk": "5",
            "shortcode": "abc5",
            "taken_at": "2024-01-17T18:00:00",
            "media_type": 2,
            "like_count": 300,
            "comment_count": 30,
            "view_count": 5000,
            "caption_text": "#python #reels #viral @user3",
            "location": "Montevideo",
            "username": "user_b",
            "hashtags": ["python", "reels", "viral"],
            "mentions": ["user3"],
            "raw_engagement": 330,
        },
    ])
