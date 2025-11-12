"""CSV writer for scraped profiles."""

from __future__ import annotations

import csv
import json
import logging
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import List

LOGGER = logging.getLogger(__name__)


@dataclass
class ProfileRecord:
    """Structured representation of a scraped profile."""

    full_name: str = ""
    headline: str = ""
    location: str = ""
    about: str = ""
    current_company: str = ""
    current_title: str = ""
    experience: List[dict] = field(default_factory=list)
    education: List[dict] = field(default_factory=list)
    profile_url: str = ""
    scraped_at: str = ""

    def to_row(self) -> dict:
        """Convert the record to a serialisable row dictionary."""
        payload = asdict(self)
        payload["experience"] = json.dumps(self.experience, ensure_ascii=False)
        payload["education"] = json.dumps(self.education, ensure_ascii=False)
        return payload


CSV_HEADERS = [
    "full_name",
    "headline",
    "location",
    "about",
    "current_company",
    "current_title",
    "experience",
    "education",
    "profile_url",
    "scraped_at",
]


def ensure_parent(path: Path) -> None:
    """Create the parent directory for ``path`` if necessary."""
    if not path.parent.exists():
        LOGGER.debug("Creating directory %s", path.parent)
        path.parent.mkdir(parents=True, exist_ok=True)


def write_records(path: Path, records: List[ProfileRecord], append: bool) -> None:
    """Persist ``records`` to ``path`` using UTF-8 CSV output."""
    ensure_parent(path)
    file_exists = path.exists() and append
    mode = "a" if append else "w"
    with path.open(mode, encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_HEADERS)
        if not file_exists:
            writer.writeheader()
        for record in records:
            writer.writerow(record.to_row())

