"""Sanity check that the scraper can process local fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest
from selenium.common.exceptions import WebDriverException

from scraper.config import ScraperConfig
from scraper.profile_scraper import ProfileScraper
from scraper.utils import load_profile_urls


@pytest.mark.integration
def test_scrape_local_fixtures(tmp_path: Path) -> None:
    input_file = Path("data/sample_profile_urls.txt")
    urls = load_profile_urls(input_file)
    config = ScraperConfig(
        input_path=input_file,
        output_path=tmp_path / "profiles.csv",
        append=False,
        headless=True,
        min_delay=0.0,
        max_delay=0.0,
        max_retries=1,
        backoff_factor=1.5,
        robots_check=False,
    )

    scraper = ProfileScraper(config=config)
    try:
        records = scraper.scrape(urls)
    except WebDriverException as exc:  # pragma: no cover - environment dependent
        pytest.skip(f"ChromeDriver not available: {exc}")

    assert len(records) == 3
    names = {record.full_name for record in records}
    assert {"Alex Jordan", "Morgan Lee", "Sam Taylor"} <= names

    alex = next(record for record in records if record.full_name == "Alex Jordan")
    assert alex.current_company == "Horizon Labs"
    assert alex.current_title == "Senior Product Manager"
    assert alex.experience[0]["company"] == "Horizon Labs"

