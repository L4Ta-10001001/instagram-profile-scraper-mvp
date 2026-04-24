# instagram-scraper Specification

## Purpose
Authenticated hashtag scraping via instagrapi with rate-limit protection and session persistence.

## Requirements

### Requirement: Authentication and Session Persistence
The system MUST authenticate using credentials from .env file and MUST persist session to .session.json to avoid re-login.

#### Scenario: Successful Login
- GIVEN .env contains valid Instagram credentials and no .session.json exists
- WHEN the scraper initializes
- THEN it successfully authenticates via instagrapi
- AND saves the session to .session.json

#### Scenario: Missing Credentials
- GIVEN .env is missing Instagram credentials
- WHEN the scraper initializes
- THEN it exits with a clear error message

### Requirement: Data Collection
The system MUST fetch posts via hashtag_medias_recent() up to a configurable max (default 200) and MUST store each post as a JSON line in data/raw/{hashtag}_{timestamp}.jsonl.

#### Scenario: Successful Scrape
- GIVEN a valid hashtag and a target amount of 200
- WHEN the scrape command is executed
- THEN it fetches up to 200 posts
- AND stores them sequentially in data/raw/{hashtag}_{timestamp}.jsonl

#### Scenario: Empty Hashtag
- GIVEN a hashtag with 0 posts
- WHEN the scrape command is executed
- THEN it completes successfully
- AND creates an empty JSONL file

### Requirement: Rate Limiting
The system MUST apply a randomized delay between requests (1.5–4s) and MUST handle rate limit errors gracefully (log + stop, do not crash).

#### Scenario: Rate Limit Hit
- GIVEN the scraper is actively fetching posts
- WHEN Instagram returns a rate limit error (e.g. 429)
- THEN the system logs the error
- AND stops the scraping process
- AND saves the partial results fetched so far
