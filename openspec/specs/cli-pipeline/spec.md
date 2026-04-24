# cli-pipeline Specification

## Purpose
A Typer-based CLI providing scrape, analyze, report, and full-run commands for the Instagram hashtag analyzer pipeline.

## Requirements

### Requirement: Configuration and UX
The system MUST read `config.yaml` for default values (with CLI flags overriding config), MUST display rich progress bars during scraping, and MUST exit with code 1 and a descriptive error message on invalid input.

#### Scenario: Invalid analyze input
- GIVEN the user runs the `analyze` command with a non-existent input file
- WHEN the command executes
- THEN the system exits with code 1 and displays a descriptive error message

### Requirement: CLI Commands
The system MUST provide the following commands:
- `scrape`: `--hashtag` (required), `--amount` (default 200), `--output-dir` (default data/raw/)
- `analyze`: `--input` (required, .jsonl path), `--output-dir` (default data/processed/)
- `report`: `--input` (required, processed CSV path), `--output` (default data/report.html)
- `run`: `--hashtag` (required), `--amount` (default 200) — runs full pipeline end to end

#### Scenario: Full pipeline success
- GIVEN a valid hashtag (e.g., "python") and amount (100)
- WHEN the user executes `run --hashtag python --amount 100`
- THEN the system sequentially runs the scrape, analyze, and report phases successfully, producing the final HTML report

#### Scenario: Missing required argument
- GIVEN the user executes `scrape` without the `--hashtag` argument
- WHEN the CLI parses the input
- THEN the system exits with code 1 and a missing argument error