"""Application configuration.

Merges values from three sources (lowest → highest priority):
1. Hard-coded defaults in AppConfig field definitions
2. config.yaml — runtime defaults for non-secret settings
3. .env / real environment variables — secrets and overrides
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _load_yaml(path: Path = Path("config.yaml")) -> dict[str, Any]:
    """Load config.yaml and return a flat dict of settings.

    The YAML is structured in sections (scraper, output).  We flatten
    the values we care about so they can be used as pydantic defaults.
    """
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as fh:
        raw: dict[str, Any] = yaml.safe_load(fh) or {}

    flat: dict[str, Any] = {}

    scraper = raw.get("scraper", {})
    flat["max_posts"] = scraper.get("max_posts", 200)
    flat["delay_min"] = scraper.get("delay_min", 1.5)
    flat["delay_max"] = scraper.get("delay_max", 4.0)
    flat["session_file"] = scraper.get("session_file", ".session.json")

    output = raw.get("output", {})
    flat["raw_dir"] = output.get("raw_dir", "data/raw")
    flat["processed_dir"] = output.get("processed_dir", "data/processed")
    flat["report_path"] = output.get("report_path", "data/report.html")

    return flat


class AppConfig(BaseSettings):
    """Centralised application configuration.

    Field priority (highest wins):
      real env var  >  .env file  >  YAML value  >  field default
    """

    # --- Credentials (any one auth mode is enough) ---
    # Mode A: sessionid cookie (recommended fallback when login/password is blocked)
    ig_sessionid: str | None = None
    # Mode B: traditional username/password login
    ig_username: str | None = None
    ig_password: str | None = None

    # --- Scraper tunables ---
    max_posts: int = 200
    delay_min: float = 1.5
    delay_max: float = 4.0

    # --- Paths ---
    output_dir: Path = Path("data")
    session_file: Path = Path(".session.json")
    raw_dir: Path = Path("data/raw")
    processed_dir: Path = Path("data/processed")
    report_path: Path = Path("data/report.html")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        # Allow extra fields so YAML keys that don't map to a field are ignored
        extra="ignore",
    )

    @field_validator("delay_max")
    @classmethod
    def delay_max_gte_min(cls, v: float, info: Any) -> float:  # noqa: ANN401
        """Ensure delay_max >= delay_min."""
        delay_min = info.data.get("delay_min", 1.5)
        if v < delay_min:
            raise ValueError(
                f"delay_max ({v}) must be >= delay_min ({delay_min})"
            )
        return v


def get_config(yaml_path: Path = Path("config.yaml")) -> AppConfig:
    """Build AppConfig merging YAML defaults with env vars.

    YAML values are passed as *init kwargs* so they act as defaults that
    env vars (and the .env file) can still override.
    """
    yaml_defaults = _load_yaml(yaml_path)
    return AppConfig(**yaml_defaults)  # type: ignore[arg-type]
