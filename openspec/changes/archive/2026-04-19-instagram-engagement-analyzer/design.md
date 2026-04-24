# Design: Instagram Hashtag Engagement Analyzer

## 1. Technical Approach

The system implements a strict 3-layer pipeline where each layer owns a single responsibility: `scraper/` encapsulates ALL Instagram side effects (auth, pagination, rate-limiting, .jsonl persistence), `analysis/` contains exclusively pure pandas functions that transform DataFrames without any I/O (making the entire analytical core testable without an Instagram connection), and `visualization/` builds plotly figures and assembles them into a single self-contained HTML report. The `cli.py` typer app orchestrates these layers through four commands (`scrape`, `analyze`, `report`, `run`) while `config.py` centralizes all runtime configuration via pydantic Settings loading from both `config.yaml` and `.env`.

## 2. Architecture Decisions

| Decision | Choice | Alternatives Rejected | Rationale |
|----------|--------|----------------------|-----------|
| Instagram client library | instagrapi (subzeroid fork, pinned) | instagram-private-api, Selenium, official Graph API | subzeroid fork is actively maintained (2026); Graph API requires business account approval; Selenium is brittle and slow |
| Raw data storage | .jsonl (JSON Lines) | SQLite, CSV, plain JSON | Streaming-friendly (one object per line), preserves nested types (location, usertags), trivial append on crash recovery; SQLite is overkill at ≤200 posts; CSV loses nested structure |
| Report output | plotly single-file HTML | Streamlit, Dash, matplotlib PNG | Self-contained (no server), interactive (zoom/hover/filter), shareable with professor as single file; Streamlit/Dash require a running process |
| CLI framework | typer | argparse, click | Type-safe from function signatures, auto-generates `--help`, less boilerplate than argparse; click is typer's backend anyway |
| Configuration | pydantic BaseSettings + .env | dataclasses, raw dict, dynaconf | Validates types at load time, merges env vars automatically, integrates with python-dotenv natively |
| Analysis layer purity | Zero I/O pure functions | Mixed I/O + compute | Enables full unit testing with fixture DataFrames — no mocks, no Instagram connection, no filesystem |
| Engagement metric | RES = raw_eng / mean(raw_eng) | Classic ER (likes+comments)/followers | follower_count requires extra API call per author (~200 calls); RES is statistically valid for within-hashtag comparison |

## 3. Data Flow

```
User
 │
 ▼
cli.py (typer)
 │
 ├─── scrape ──► scraper/client.py (auth + session)
 │                    │
 │               scraper/hashtag.py (pagination + rate limit)
 │                    │
 │               data/raw/{hashtag}_{ts}.jsonl
 │
 ├─── analyze ──► analysis/parser.py (extract hashtags/mentions from caption)
 │                    │
 │               analysis/metrics.py (RES, flags)
 │                    │
 │               analysis/aggregator.py (groupby: type, hour, author)
 │                    │
 │               data/processed/{hashtag}_{ts}.csv
 │
 └─── report ──► visualization/charts.py (plotly figures)
                     │
                visualization/report.py (assemble HTML)
                     │
                data/report.html
```

## 4. File Manifest

```
web-scrapper/
├── pyproject.toml              — poetry deps + tool config (ruff, mypy, pytest)
├── README.md                   — setup instructions, ghost account setup, usage
├── config.yaml                 — runtime defaults (max_posts, delays, paths)
├── .env                        — IG_USERNAME, IG_PASSWORD (gitignored)
├── .session.json               — instagrapi session cache (gitignored)
├── .gitignore                  — excludes .env, .session.json, data/, __pycache__
├── web_scrapper/
│   ├── __init__.py             — package marker
│   ├── __main__.py             — entry point: python -m web_scrapper
│   ├── cli.py                  — typer app with scrape/analyze/report/run commands
│   ├── config.py               — pydantic Settings model, loads config.yaml + .env
│   ├── scraper/
│   │   ├── __init__.py
│   │   ├── client.py           — instagrapi Client setup, login, session save/load
│   │   ├── hashtag.py          — hashtag_medias_recent() pagination, delay, .jsonl writer
│   │   └── models.py           — pydantic PostRecord model (raw post data shape)
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── metrics.py          — compute_res(), flag_hidden_likes() — pure functions
│   │   ├── parser.py           — extract_hashtags(), extract_mentions() from caption — pure
│   │   └── aggregator.py       — by_media_type(), by_hour(), top_authors() — pure pandas
│   └── visualization/
│       ├── __init__.py
│       ├── charts.py           — one function per plotly chart, returns go.Figure
│       └── report.py           — assemble_html(): combines all figures into single HTML
├── data/
│   ├── raw/                    — {hashtag}_{timestamp}.jsonl (gitignored)
│   ├── processed/              — {hashtag}_{timestamp}.csv (gitignored)
│   └── charts/                 — optional PNG exports (gitignored)
└── tests/
    ├── conftest.py             — shared fixtures (sample DataFrame, sample captions)
    ├── test_metrics.py         — unit tests for metrics.py pure functions
    ├── test_parser.py          — unit tests for parser.py
    ├── test_aggregator.py      — unit tests for aggregator.py
    └── fixtures/
        └── sample_posts.jsonl  — 10 sample posts for testing without Instagram
```

## 5. Key Data Contracts

### PostRecord (scraper/models.py)

Stored per line in .jsonl:

```python
class PostRecord(BaseModel):
    pk: str
    shortcode: str
    taken_at: datetime          # UTC
    media_type: int             # 1=Photo, 2=Video/Reel, 8=Carousel
    like_count: int
    comment_count: int
    view_count: int | None      # only for media_type=2
    caption_text: str
    location: str | None
    username: str
    hashtags: list[str]         # parsed from caption_text
    mentions: list[str]         # parsed from caption_text
```

### Processed DataFrame columns

All PostRecord fields plus computed columns:

| Column | Type | Source |
|--------|------|--------|
| raw_engagement | int | likes + comments |
| res | float | raw_engagement / mean(raw_engagement) |
| potentially_hidden_likes | bool | like_count == 0 flag |
| hour_of_day | int | taken_at.hour |
| day_of_week | str | taken_at.day_name() |

### AppConfig (config.py)

```python
class AppConfig(BaseSettings):
    ig_username: str            # from .env
    ig_password: str            # from .env
    max_posts: int = 200
    delay_min: float = 1.5
    delay_max: float = 4.0
    output_dir: Path = Path("data")
    session_file: Path = Path(".session.json")
```

## 6. Testing Strategy

| Layer | What to Test | Tool | Notes |
|-------|-------------|------|-------|
| analysis/metrics.py | RES computation, all-zero edge case, empty DF | pytest | Pure — no mocking needed |
| analysis/parser.py | hashtag/mention extraction, empty caption, special chars | pytest | Fixture strings |
| analysis/aggregator.py | groupby correctness, single-type dataset | pytest | Fixture DataFrames |
| cli.py | exit codes, error messages, command routing | pytest + typer CliRunner | Mock scraper layer |
| visualization/report.py | HTML generated, contains expected div ids | pytest | Check output file |
| scraper/ | NOT unit tested (external API) | — | Manual smoke test only |

## 7. Migration / Rollout

No migration required — new project, greenfield codebase.

## 8. Open Questions

None — all decisions resolved during exploration and proposal phases.
