# Tasks: Instagram Hashtag Engagement Analyzer

## Phase 1: Infrastructure & Config

- [x] 1.1 Add project deps/tooling in `pyproject.toml` (poetry, typer, instagrapi, pandas, plotly, pydantic, rich, pytest, ruff, mypy).
- [x] 1.2 Add `.gitignore` and `config.yaml` defaults for `.env`, `.session.json`, `data/`, and runtime paths.
- [x] 1.3 Create `web_scrapper/config.py` with `AppConfig` loading `.env` + `config.yaml` values.
- [x] 1.4 Add `web_scrapper/__init__.py` and `web_scrapper/__main__.py` entrypoint wiring.
- [x] 1.5 Add `tests/conftest.py`, `tests/fixtures/sample_posts.jsonl`, and `data/{raw,processed,charts}/` structure.

## Phase 2: Scraper Layer

- [x] 2.1 Create `web_scrapper/scraper/models.py` with `PostRecord` validation for raw Instagram post data.
- [x] 2.2 Implement `web_scrapper/scraper/client.py` for instagrapi init, login, session load/save, and missing-credential failure.
- [x] 2.3 Implement `web_scrapper/scraper/hashtag.py` to paginate `hashtag_medias_recent()`, randomize delay, and append `.jsonl` with partial-save on rate limit.

## Phase 3: Analysis Layer

- [x] 3.1 Implement `web_scrapper/analysis/parser.py` with pure `extract_hashtags()` and `extract_mentions()` regex helpers.
- [x] 3.2 Implement `web_scrapper/analysis/metrics.py` with `compute_res()` and `flag_hidden_likes()` edge-case handling.
- [x] 3.3 Implement `web_scrapper/analysis/aggregator.py` for `by_media_type()`, `by_hour()`, `by_day()`, `top_authors()`, and hashtag co-occurrence.
- [x] 3.4 Wire analysis DataFrame enrichment in the CLI flow so processed CSVs include `raw_engagement`, `res`, and time columns.

## Phase 4: Visualization Layer

- [x] 4.1 Implement `web_scrapper/visualization/charts.py` with the 7 Plotly figure builders from the spec.
- [x] 4.2 Implement `web_scrapper/visualization/report.py` to assemble all figures into one self-contained HTML file.
- [x] 4.3 Add report metadata header (hashtag, post count, date range, generation timestamp).
- [x] 4.4 Ensure Plotly exports use inline JS only (`include_plotlyjs="inline"`).

## Phase 5: CLI Wiring

- [x] 5.1 Implement `web_scrapper/cli.py` Typer app with `scrape`, `analyze`, `report`, and `run` commands.
- [x] 5.2 Add config defaults/CLI overrides, required-arg validation, and exit code 1 error handling.
- [x] 5.3 Add rich progress feedback for scrape/analyze/report steps and output-path resolution.
- [x] 5.4 Connect end-to-end pipeline: scrape → analyze → report with filesystem outputs in `data/`.

## Phase 6: Tests

- [x] 6.1 Add `tests/test_parser.py` for normal, empty, and special-char caption extraction.
- [x] 6.2 Add `tests/test_metrics.py` for RES, empty/all-zero frames, and hidden-likes flags.
- [x] 6.3 Add `tests/test_aggregator.py` for type/hour/author grouping on fixture data.
- [x] 6.4 Add `tests/test_cli.py` for `run` success, missing hashtag, and missing input file failures.
- [x] 6.5 Add report smoke coverage (`tests/test_report.py`) to assert offline HTML generation.

## Phase 7: Documentation

- [x] 7.1 Update `README.md` with setup, ghost-account `.env` config, and usage examples for each CLI command.

### Implementation Order
Build config and package scaffolding first, then scraper primitives, then pure analysis, then charts/reporting, then CLI orchestration, and finish with tests/docs so every later layer can rely on stable contracts.

### Next Step
Ready for implementation (sdd-apply).
