# engagement-analysis Specification

## Purpose
RES metric computation, content-type breakdown, temporal patterns, top-authors, and hashtag co-occurrence analysis from scraped Instagram data.

## Requirements

### Requirement: Data Loading and Purity
The system MUST load `.jsonl` files into a pandas DataFrame. Analysis functions MUST be pure (no I/O, no Instagram API calls).

#### Scenario: Empty dataset
- GIVEN a .jsonl file with 0 posts
- WHEN the analysis pipeline loads the file
- THEN it returns empty data structures without errors

### Requirement: Engagement Metric Computation
The system MUST compute `raw_engagement` as `like_count + comment_count` per post, and MUST compute RES as `raw_engagement / mean(raw_engagement)` for the dataset.

#### Scenario: Normal mixed dataset
- GIVEN a dataset of posts with varying likes and comments
- WHEN the engagement metrics are computed
- THEN each post is assigned a correct `raw_engagement` and a relative RES score

### Requirement: Hidden Likes Detection
The system MUST flag posts where `like_count == 0` as `potentially_hidden_likes = True`.

#### Scenario: All like_counts are 0
- GIVEN a dataset where all posts have 0 likes (hidden likes feature active)
- WHEN the hidden likes detection runs
- THEN all posts are flagged as `potentially_hidden_likes = True`

### Requirement: Data Breakdown and Aggregation
The system MUST compute engagement breakdown by `media_type` (Photo/Video/Carousel), post frequency by day and by hour-of-day, top-10 authors by total `raw_engagement`, and parse `caption_text` to extract top-20 co-occurring hashtags.