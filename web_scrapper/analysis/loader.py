"""Data loading and saving utilities for the analysis layer."""
from __future__ import annotations
from pathlib import Path
import pandas as pd

from web_scrapper.analysis.metrics import enrich_dataframe


def load_jsonl(path: Path) -> pd.DataFrame:
    """
    Load a .jsonl file into a pandas DataFrame.
    Each line is a JSON PostRecord.
    Returns empty DataFrame if file is empty.
    """
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")

    df = pd.read_json(path, lines=True)
    if df.empty:
        return df

    return df


def load_and_enrich(path: Path) -> pd.DataFrame:
    """Load .jsonl and apply all computed columns via enrich_dataframe."""
    df = load_jsonl(path)
    if df.empty:
        return df
    return enrich_dataframe(df)


def save_processed(df: pd.DataFrame, output_dir: Path, hashtag: str) -> Path:
    """
    Save enriched DataFrame as CSV.
    Returns the path to the saved CSV.
    """
    from datetime import datetime, timezone
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    output_path = output_dir / f"{hashtag}_{timestamp}.csv"
    df.to_csv(output_path, index=False)
    return output_path
