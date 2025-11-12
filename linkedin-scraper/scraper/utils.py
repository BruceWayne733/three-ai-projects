"""Utility helpers for the Selenium scraper."""

from __future__ import annotations

import logging
import random
import time
from pathlib import Path
from typing import List
from urllib.parse import urlparse, urljoin
from urllib.request import urlopen

LOGGER = logging.getLogger(__name__)


def load_profile_urls(path: Path) -> List[str]:
    """Read newline-separated profile URLs from ``path``.

    Lines that look like filesystem paths (no scheme) are converted to ``file://`` URIs.
    """
    with path.open("r", encoding="utf-8") as handle:
        urls: List[str] = []
        for raw in handle:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            parsed = urlparse(line)
            if parsed.scheme:
                urls.append(line)
            else:
                file_url = Path(line).expanduser().resolve().as_uri()
                LOGGER.debug("Converted %s to file URL %s", line, file_url)
                urls.append(file_url)
    return urls


def polite_delay(min_delay: float, max_delay: float) -> None:
    """Sleep for a random duration between ``min_delay`` and ``max_delay`` seconds."""
    delay = random.uniform(min_delay, max_delay)
    LOGGER.debug("Sleeping for %.2f seconds", delay)
    time.sleep(delay)


def exponential_backoff(attempt: int, base_delay: float = 1.0, factor: float = 2.0, max_delay: float = 60.0) -> float:
    """Return the backoff duration for a zero-indexed ``attempt``."""
    delay = min(base_delay * (factor ** attempt), max_delay)
    LOGGER.debug("Backoff delay for attempt %d: %.2f seconds", attempt, delay)
    return delay


def check_robots_txt(url: str) -> bool:
    """Naively check whether scraping the URL is allowed by robots.txt.

    The function fetches ``/robots.txt`` for the host in ``url`` and searches
    for a disallow rule that matches the path. It's intentionally simple and is
    not a full-fledged crawler compliance engine.
    """
    parsed = urlparse(url)

    if parsed.scheme in {"", "file"}:
        LOGGER.debug("Robots check skipped for local URL: %s", url)
        return True

    robots_url = urljoin(f"{parsed.scheme}://{parsed.netloc}", "/robots.txt")
    try:
        with urlopen(robots_url, timeout=5) as response:
            content = response.read().decode("utf-8", errors="ignore")
    except Exception as exc:  # noqa: BLE001 - best effort check
        LOGGER.warning("Unable to fetch robots.txt (%s): %s", robots_url, exc)
        return True

    path = parsed.path or "/"
    disallow_lines = [
        line.split(":")[1].strip()
        for line in content.splitlines()
        if line.lower().startswith("disallow:")
    ]
    allowed = all(not path.startswith(disallowed) for disallowed in disallow_lines if disallowed)
    if not allowed:
        LOGGER.error("robots.txt for %s disallows path %s", parsed.netloc, path)
    else:
        LOGGER.debug("robots.txt allows %s", url)
    return allowed

