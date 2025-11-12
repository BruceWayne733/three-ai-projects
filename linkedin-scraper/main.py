"""CLI entry point for the ethical Selenium scraper demo."""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path

from scraper.config import DEFAULT_CONFIG, ScraperConfig
from scraper.profile_scraper import ProfileScraper
from scraper.utils import load_profile_urls
from scraper.writer import write_records


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scrape profile-like pages using Selenium with ethical safeguards.",
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_CONFIG.input_path,
        help="Text file containing profile URLs (one per line).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_CONFIG.output_path,
        help="CSV file to write results to.",
    )
    parser.add_argument(
        "--append",
        action="store_true",
        help="Append to the output file instead of overwriting it.",
    )
    headless_group = parser.add_mutually_exclusive_group()
    headless_group.add_argument("--headless", action="store_true", dest="headless", help="Run Chrome in headless mode.")
    headless_group.add_argument("--no-headless", action="store_false", dest="headless", help="Run Chrome with a visible window.")
    parser.set_defaults(headless=DEFAULT_CONFIG.headless)

    parser.add_argument("--min-delay", type=float, default=DEFAULT_CONFIG.min_delay, help="Minimum delay between requests.")
    parser.add_argument("--max-delay", type=float, default=DEFAULT_CONFIG.max_delay, help="Maximum delay between requests.")
    parser.add_argument("--max-retries", type=int, default=DEFAULT_CONFIG.max_retries, help="Number of retries per profile.")
    parser.add_argument("--backoff-factor", type=float, default=DEFAULT_CONFIG.backoff_factor, help="Factor for exponential backoff.")
    parser.add_argument(
        "--respect-robots",
        action="store_true",
        help="Enable robots.txt checks before scraping remote URLs.",
    )
    parser.add_argument("--chrome-binary", type=Path, default=None, help="Optional path to the Chrome/Chromium binary.")
    parser.add_argument("--chrome-driver", type=Path, default=None, help="Optional path to the ChromeDriver executable.")

    parser.add_argument("--log-level", default="INFO", help="Logging level (DEBUG, INFO, WARNING, ERROR).")
    return parser.parse_args()


def build_config(args: argparse.Namespace) -> ScraperConfig:
    return ScraperConfig(
        input_path=args.input,
        output_path=args.output,
        append=args.append,
        headless=args.headless,
        min_delay=args.min_delay,
        max_delay=args.max_delay,
        max_retries=args.max_retries,
        backoff_factor=args.backoff_factor,
        robots_check=args.respect_robots,
        chrome_binary=args.chrome_binary,
        chrome_driver_path=args.chrome_driver,
    )


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )


def main() -> int:
    args = parse_args()
    configure_logging(args.log_level)

    config = build_config(args)
    if not config.input_path.exists():
        logging.error("Input file %s does not exist.", config.input_path)
        return 1

    try:
        urls = load_profile_urls(config.input_path)
    except OSError as exc:
        logging.error("Unable to read URLs from %s: %s", config.input_path, exc)
        return 1

    if not urls:
        logging.warning("No URLs to process.")
        return 0

    username = os.environ.get("LINKEDIN_EMAIL")
    password = os.environ.get("LINKEDIN_PASSWORD")

    scraper = ProfileScraper(config=config, username=username, password=password)
    records = scraper.scrape(urls)
    if not records:
        logging.warning("No records extracted. No CSV written.")
        return 0

    write_records(config.output_path, records, append=config.append)
    logging.info("Wrote %d records to %s", len(records), config.output_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())

