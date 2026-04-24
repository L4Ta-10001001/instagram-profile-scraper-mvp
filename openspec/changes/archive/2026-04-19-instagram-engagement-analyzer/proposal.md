# Proposal: Instagram Hashtag Engagement Analyzer

## 1. Intent
To build a highly robust, 3-layer pipeline (scraper, analysis, visualization) that extracts and analyzes Instagram hashtag engagement data without exceeding rate limits, and exports a rich, self-contained HTML dashboard. 

## 2. Proposed Approach
- **Scraper Layer (`instagram-scraper`)**: Use the `instagrapi` library (specifically the `subzeroid` fork) with a mandatory authenticated "ghost" account to bypass anonymous access restrictions. It will use `hashtag_medias_recent()` to fetch up to 200 posts per hashtag and persist raw data as `.jsonl` (JSON Lines).
- **Analysis Layer (`engagement-analysis`)**: Process data using pure `pandas` functions, completely decoupled from the Instagram API. This allows full testability. We will substitute follower count (which requires an extra API call) with a Relative Engagement Score (RES) calculated as `(likes + comments) / mean(engagement in dataset)`.
- **Visualization Layer (`visual-report`)**: Use `plotly.express` to generate static charts (e.g., top-20 hashtag co-occurrence bar charts) and bundle them into a single, portable HTML report—eliminating the need for a web server like Streamlit or Dash.
- **CLI Interface (`cli-pipeline`)**: Build a 4-command CLI using `typer`: `scrape`, `analyze`, `report`, and `run` (executes the full pipeline end-to-end), supporting `.env` and `config.yaml`.

## 3. New Capabilities (Delta Specs)
- `instagram-scraper`: Authenticated hashtag scraping via instagrapi with rate-limit protection and session persistence.
- `engagement-analysis`: RES metric computation, content-type breakdown, temporal patterns, top-authors, hashtag co-occurrence.
- `visual-report`: Single-file HTML dashboard with plotly charts covering all analysis dimensions.
- `cli-pipeline`: typer CLI with 4 commands (scrape, analyze, report, run) and config.yaml support.

## 4. Risks & Mitigations
- **R1 (HIGH): Instagram ToS / account ban risk.**
  - *Mitigation*: Cap requests at 200 posts per run/session. Include sleep delays if necessary.
- **R2 (HIGH): Ghost account required — hidden complexity for first-time setup.**
  - *Mitigation*: Clearly document the setup process and session state management in the README.
- **R3 (MEDIUM): instagrapi breaking changes.**
  - *Mitigation*: Pin the `instagrapi` library version tightly and specifically use the `subzeroid` fork.
- **R4 (MEDIUM): like_count=0 for hidden likes on some posts.**
  - *Mitigation*: Ensure the RES calculation safely handles zero values without crashing or skewing the mean improperly.

## 5. Rollback Plan
This is a new project with no pre-existing code.
- **Rollback**: Delete the repository/files. No data migration or backward compatibility handling is needed.

## 6. Success Criteria
- [ ] Can scrape 200 posts for a given hashtag and store as `.jsonl`.
- [ ] Can compute RES and all defined metrics from stored data.
- [ ] Can generate a self-contained HTML report with all charts.
- [ ] CLI `run` command executes full pipeline in one step.
- [ ] Analysis layer is completely testable without an Instagram connection.