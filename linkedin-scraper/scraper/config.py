"""Configuration helpers for the scraper CLI."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class ScraperConfig:
    """Runtime configuration for the profile scraper."""

    input_path: Path
    output_path: Path
    append: bool = False
    headless: bool = True
    min_delay: float = 2.0
    max_delay: float = 5.0
    max_retries: int = 3
    backoff_factor: float = 2.0
    robots_check: bool = False
    chrome_binary: Optional[Path] = None
    chrome_driver_path: Optional[Path] = None


DEFAULT_CONFIG = ScraperConfig(
    input_path=Path("data/sample_profile_urls.txt"),
    output_path=Path("output/profiles.csv"),
    robots_check=False,
)

