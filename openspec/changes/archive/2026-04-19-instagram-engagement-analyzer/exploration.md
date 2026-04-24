# Exploration: Instagram Hashtag Engagement Analyzer

**Change**: instagram-engagement-analyzer  
**Date**: 2026-04-19  
**Status**: Complete — ready for proposal

---

## Current State

This is a **new project** (empty directory, no existing code). The `openspec/` structure and `config.yaml` were created by `sdd-init`. There is no source code, no `pyproject.toml`, no tests, no virtual environment — everything must be built from scratch.

**Confirmed project context** (from `openspec/config.yaml`):
- Python 3.11+, instagrapi, pandas, plotly/matplotlib, rich
- Architecture: script-based pipeline — collect → analyze → visualize
- Package manager: poetry (not yet initialized)
- Scope: academic/learning, public data only, punctual runs

---

## 1. instagrapi Capabilities Research

### Authentication Reality (CRITICAL finding)

**instagrapi REQUIRES a logged-in Instagram account for all hashtag methods.** There is NO anonymous/unauthenticated access. Every code example in the official docs begins with:

```python
cl = Client()
cl.login(USERNAME, PASSWORD)
```

The library uses Instagram's **Private Mobile API** (mimicking the Android app), which requires a session cookie tied to a valid account. The "public web API" paths (`_a1`, `_gql` suffixes) are fallback routes that still require an active session for most hashtag endpoints.

**Implication**: A dedicated "ghost" or "burner" Instagram account must be created for this project. Credentials must be stored securely (env vars, not hard-coded).

### Available Hashtag Methods

| Method | Route | Default amount | Notes |
|--------|-------|---------------|-------|
| `hashtag_medias_top(name, amount=9)` | Public web → Private fallback | 9 | Instagram's algorithmically ranked "best" posts; very limited ceiling (~9-50 reliably) |
| `hashtag_medias_recent(name, amount=27)` | Public web → Private fallback | 27 | Chronologically newest posts; supports larger volumes |
| `hashtag_medias_reels_v1(name, amount=27)` | Private only | 27 | Reels/clips only |
| `hashtag_medias_v1_chunk(name, max_amount, tab_key, max_id)` | Private | — | **Resumable pagination** via cursor — best for bulk scraping |

**`top` vs `recent` comparison**:

| Dimension | `hashtag_medias_top` | `hashtag_medias_recent` |
|-----------|----------------------|------------------------|
| Volume    | Very limited (~9-50) | Higher (100s possible with pagination) |
| Selection | Algorithm-curated (biased toward high engagement) | Chronological (representative sample) |
| Engagement data bias | Skewed high (selection bias) | More representative distribution |
| Analytical utility | Poor for engagement distribution | Good for time series, frequency analysis |
| Rate limit risk | Low (small volume) | Higher (more requests) |

**Recommendation**: Use `hashtag_medias_recent()` with cursor-based pagination for real analysis. `hashtag_medias_top()` useful only as a comparison baseline.

### Media Object Fields Available Per Post

From the confirmed API response (`Media` model), these fields are available:

```python
{
  "pk": int,                    # Integer media ID
  "id": str,                   # "pk_user_id" string
  "code": str,                 # Shortcode (used in instagram.com/p/{code}/)
  "taken_at": datetime,        # UTC datetime of publication
  "media_type": int,           # 1=Photo, 2=Video/Reel/IGTV, 8=Album/Carousel
  "product_type": str,         # "feed" | "clips" | "igtv" | ""
  "like_count": int,           # Likes
  "comment_count": int,        # Comments
  "view_count": int,           # Views (videos only, else 0)
  "video_duration": float,     # Seconds (videos only)
  "caption_text": str,         # Full caption (contains hashtags, mentions)
  "location": {                # Optional, nullable
    "pk": int, "name": str, "lat": float, "lng": float
  },
  "user": {
    "pk": int, "username": str, "full_name": str
  },
  "usertags": List[Usertag],   # Tagged users
  "resources": List[Resource], # Carousel items (each with media_type)
  "thumbnail_url": HttpUrl,    # Cover image URL
  "video_url": HttpUrl,        # Video URL (nullable)
}
```

**Fields NOT available per post without additional requests**:
- `follower_count` of the author → requires `user_info(user_pk)` — separate request per post
- Full hashtag list parsed separately → must extract from `caption_text` with regex
- Mention list → must extract from `caption_text` with `@username` regex

### Rate Limits & Risk Mitigation

Instagram imposes aggressive rate limiting at the session level. Key behaviors:
- **Soft limit**: After ~200 requests in a session, responses slow or start returning empty
- **Hard limit / Challenge**: After aggressive scraping, Instagram triggers CAPTCHA or 2FA challenge, effectively suspending the session
- **Account ban**: Repeated violations lead to permanent account suspension

**Mitigation strategy**:
- `time.sleep(random.uniform(1.5, 4.0))` between API calls (randomized to avoid pattern detection)
- Persist session cookies to disk (`cl.dump_settings(path)` / `cl.load_settings(path)`) — avoid re-login on every run
- Cursor-based pagination with checkpoint saving — resume if interrupted
- Cap per-run scraping to ≤200 posts recommended for safety
- Proxy rotation is possible but overkill for academic use

---

## 2. Engagement Metrics Analysis

### The Follower Problem

The classic engagement rate formula:

```
ER = (likes + comments) / follower_count × 100
```

**Cannot be applied** because `follower_count` is not part of the `Media` object — it requires a separate `user_info(user_pk)` call per unique author. With 200 posts from potentially 200 different authors, that's 200 extra API calls — doubling rate limit exposure and tripling scraping time.

### Practical Alternative: Relative Engagement Score (RES)

Since we're analyzing posts **within the same hashtag**, we can normalize engagement against the **hashtag's own distribution**:

```
raw_engagement(post) = likes + comments [+ view_count if video]

RES(post) = raw_engagement(post) / mean(raw_engagement, all posts in dataset)
```

A `RES > 1.0` means above-average for this hashtag; `RES < 1.0` means below. This is statistically valid for within-hashtag comparison and academically honest.

**Alternative if follower data is desired**: Batch `user_info()` calls for **unique** authors only (deduplicated), with aggressive caching. With 200 posts from ~150 unique authors, 150 extra calls is feasible but risky. This is an optional enrichment layer.

### Meaningful Metrics to Compute

| Metric | Formula / Method | Value |
|--------|-----------------|-------|
| Raw engagement | `likes + comments` | Base signal |
| Relative Engagement Score (RES) | `raw_eng / mean(raw_eng)` | Within-hashtag comparison |
| Engagement by content type | `mean(raw_eng) group by media_type` | Photo vs Video vs Carousel |
| Post frequency over time | `count(posts) group by day/hour` | Volume trends |
| Peak posting hours | `hour(taken_at)` distribution | Optimal posting time |
| Top authors by engagement | `sum(raw_eng) group by username` | Influencer identification |
| Hashtag co-occurrence | Parse `caption_text`, count co-appearing tags | Community/topic mapping |
| Caption length vs engagement | `len(caption_text)` vs `raw_eng` scatter | Caption strategy |
| Video view rate | `view_count / mean(view_count)` for videos | Video performance |
| Location heatmap | `location.lat/lng` if present | Geographic distribution |

---

## 3. Visualization Approach Comparison

| Library | Dashboard | Interactive | Ease | Output | Suitable for academic? |
|---------|-----------|-------------|------|--------|----------------------|
| **matplotlib** | ❌ | ❌ | High | PNG/SVG | Yes — simple, zero deps |
| **plotly.express** | Partial | ✅ | Medium | HTML/PNG | **Yes — recommended** |
| **Dash** | ✅✅ | ✅✅ | Low-Medium | Web app (port) | Overkill for academic |
| **Streamlit** | ✅✅ | ✅ | High | Web app (port) | Good but requires server |
| **plotly + HTML export** | ✅ | ✅ | Medium | Single `.html` file | **Best fit** |

### Recommendation: `plotly.express` with HTML export

**Rationale**:
1. **Single self-contained HTML file** — share with professor without running a server
2. **Interactive** — zoom, hover, filter in browser out-of-the-box
3. **No additional framework overhead** — no Dash server, no Streamlit port
4. **Supports subplots** via `plotly.subplots.make_subplots()` — dashboard-like layout
5. **PNG export** also available via `kaleido` for static reports

`rich` is ideal for terminal progress output during scraping (progress bars, tables).

Charts to generate:
- Bar chart: engagement by content type (photo/video/carousel)
- Time series: post frequency per day
- Heatmap: posts by hour × weekday
- Scatter: likes vs comments (per post)
- Bar: top 10 authors by total engagement
- Word cloud / bar: top co-occurring hashtags (using `collections.Counter`)
- Box plot: RES distribution by content type

---

## 4. Project Architecture

### Separation of Concerns

Three clean layers:
1. **Scraper layer** — talks to Instagram via instagrapi, returns raw data
2. **Analysis layer** — pure pandas transformations, no I/O side effects
3. **Visualization layer** — takes analysis results, produces charts

### Raw Data Storage

**Recommendation: CSV + JSON hybrid**

| Format | Pros | Cons |
|--------|------|------|
| CSV | Human-readable, pandas-native, diffable | No nested types (usertags, location as str) |
| JSON | Preserves full nested structure | Less convenient for analysis |
| SQLite | Queryable, relational | Heavy for this scale |

**Decision**: Store raw scraped data as **JSON Lines** (`.jsonl`) — one JSON object per line, streaming-friendly, nested types preserved. Load into pandas with `pd.read_json(..., lines=True)`. Also export a flattened CSV for manual inspection.

### Configuration Management

Single `config.yaml` (separate from openspec) at project root:

```yaml
scraping:
  hashtags: ["python", "machinelearning"]
  amount_per_hashtag: 100
  delay_min: 1.5
  delay_max: 4.0
  session_file: ".session.json"

output:
  raw_dir: "data/raw"
  processed_dir: "data/processed"
  charts_dir: "data/charts"
  report_file: "data/report.html"

analysis:
  top_authors_n: 10
  top_hashtags_n: 20
```

### CLI Interface

Use Python's `argparse` or `typer` for the CLI entry point. `typer` is more elegant and type-safe:

```bash
python -m web_scrapper scrape --hashtag python --amount 100
python -m web_scrapper analyze --input data/raw/python.jsonl
python -m web_scrapper report --output data/report.html
python -m web_scrapper run --hashtag python --amount 100  # all-in-one
```

### Concrete Folder Structure

```
web-scrapper/
├── pyproject.toml              # Poetry project config
├── README.md
├── config.yaml                 # Runtime config (hashtags, limits, paths)
├── .env                        # Instagram credentials (gitignored)
├── .session.json               # Saved instagrapi session (gitignored)
├── .gitignore
│
├── web_scrapper/               # Main Python package
│   ├── __init__.py
│   ├── __main__.py             # Entry point: `python -m web_scrapper`
│   ├── cli.py                  # CLI commands (typer or argparse)
│   ├── config.py               # Config loading (pydantic or dataclass)
│   │
│   ├── scraper/
│   │   ├── __init__.py
│   │   ├── client.py           # instagrapi Client setup, session management
│   │   ├── hashtag.py          # hashtag scraping logic, pagination, rate limiting
│   │   └── models.py           # Pydantic models for scraped data (typed)
│   │
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── metrics.py          # Engagement calculations (RES, distributions)
│   │   ├── parser.py           # Caption text parsing (hashtags, mentions)
│   │   └── aggregator.py       # GroupBy ops: by type, by hour, by author
│   │
│   └── visualization/
│       ├── __init__.py
│       ├── charts.py           # Individual plotly figure builders
│       └── report.py           # Assemble dashboard HTML
│
├── data/                       # Gitignored (scraped data)
│   ├── raw/                    # {hashtag}_{timestamp}.jsonl
│   ├── processed/              # {hashtag}_{timestamp}_flat.csv
│   └── charts/                 # Optional: individual PNGs
│
├── tests/
│   ├── __init__.py
│   ├── test_metrics.py         # Unit tests for engagement formulas
│   ├── test_parser.py          # Unit tests for caption parsing
│   └── fixtures/               # Sample .jsonl files for tests (mocked data)
│
└── openspec/                   # SDD artifacts (already exists)
    ├── config.yaml
    ├── specs/
    └── changes/
```

---

## 5. Risks

### R1 — Instagram ToS Violation (HIGH)
**Issue**: instagrapi reverse-engineers Instagram's private API. This violates Instagram's Terms of Service. Meta has pursued legal action against similar scrapers.  
**Mitigation**: Academic use only, small volume, no commercial use, use `robots.txt`-friendly delays. Consider noting this in the README for the professor.

### R2 — Account Ban (HIGH)
**Issue**: The "ghost" Instagram account used for scraping can be challenged or permanently banned if rate limits are exceeded or patterns detected.  
**Mitigation**:
- Save session to disk; avoid re-login on every run
- Randomized delays between requests (1.5–4s)
- Cap to ≤200 posts per run
- If banned: create a new account (use a different email/IP)

### R3 — instagrapi Breaking Changes (MEDIUM)
**Issue**: Instagram frequently updates its private API without notice. instagrapi may break silently or with errors. The library has multiple active forks (`adw0rd/instagrapi`, `subzeroid/instagrapi`).  
**Mitigation**:
- Pin the exact version in `pyproject.toml`
- Use `subzeroid/instagrapi` (actively maintained as of 2026)
- Add `try/except` around all API calls with graceful degradation

### R4 — `like_count = 0` for Some Posts (MEDIUM)
**Issue**: Instagram has been hiding like counts on some posts since 2021. The API may return `like_count: 0` for posts with hidden likes — skewing analysis.  
**Mitigation**: Flag posts with `like_count == 0` as potentially hidden (don't treat as zero-likes), exclude from engagement statistics or analyze separately.

### R5 — Data Freshness (LOW)
**Issue**: Scraped data is a point-in-time snapshot. Likes/comments continue accumulating after scraping.  
**Mitigation**: Timestamp every scraping run. Treat all data as "snapshot at `scraped_at`". Don't re-scrape same posts (dedup by `pk`).

### R6 — Follower Count Not Available (MEDIUM, already addressed)
**Issue**: Can't compute true ER without follower counts.  
**Mitigation**: Use RES (Relative Engagement Score) as primary metric — documented and academically valid.

---

## Affected Areas

All areas are **new** (green field). No existing code to modify.

- `web_scrapper/scraper/` — core instagrapi integration
- `web_scrapper/analysis/` — pandas-based metrics engine
- `web_scrapper/visualization/` — plotly dashboard
- `web_scrapper/cli.py` + `__main__.py` — entry points
- `web_scrapper/config.py` — configuration loading
- `pyproject.toml` — dependency declaration
- `.env` + `.session.json` — secrets (gitignored)
- `data/` — output directory (gitignored)
- `tests/` — unit tests for pure logic (analysis + parser)

---

## Approaches Considered

### A. Single-script approach (reject)
One `main.py` doing everything.
- Pros: Simple to start
- Cons: Untestable, unmaintainable, violates separation of concerns
- Effort: Low
- **Decision: Rejected** — bad architecture for a software architecture course

### B. Layered package with pipeline modules (recommended) ✅
Clean `web_scrapper/` package with `scraper/`, `analysis/`, `visualization/` sub-packages.
- Pros: Testable (analysis layer is pure functions), scalable, teachable, shows real architecture
- Cons: More setup time
- Effort: Medium
- **Decision: Adopted**

### C. Async scraping with asyncio (reject for now)
Use `aiohttp` + async instagrapi wrapper for parallel scraping.
- Pros: Faster for large volumes
- Cons: instagrapi is synchronous by design; async wrappers are unstable; overkill for ≤200 posts
- Effort: High
- **Decision: Deferred** — not needed at academic scale

---

## Recommendation

**Build a clean 3-layer pipeline** with:
- `instagrapi` + session caching for scraping
- `pandas` + custom RES metric for analysis
- `plotly.express` + HTML export for the dashboard
- `typer` CLI as the single entry point
- `python-dotenv` for credential management
- JSONL as raw storage format + CSV for analysis

The architecture should cleanly demonstrate **separation of concerns** — particularly relevant for a software architecture course. The analysis layer must be **pure functions** (no side effects) so it can be unit-tested without any Instagram connection.

---

## Ready for Proposal

**Yes** — the exploration is complete. The next phase should be `sdd-propose` to define the change scope, deliverables, and implementation approach formally.

Key open decisions to resolve in proposal:
1. Which CLI library: `typer` vs `argparse` (lean toward `typer` for type safety)
2. Whether to include `user_info()` follower enrichment as optional feature
3. Whether to include a word cloud (requires `wordcloud` lib) or stick to bar charts
4. Final list of charts for the HTML report
