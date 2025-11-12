"""Core Selenium scraping logic."""

from __future__ import annotations

import logging
import time
from datetime import datetime, timezone
from typing import List, Optional

from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from . import login_adapter
from .config import ScraperConfig
from .selectors import (
    ABOUT,
    EDUCATION_CONTAINER,
    EDUCATION_DATERANGE,
    EDUCATION_DEGREE,
    EDUCATION_ITEM,
    EDUCATION_SCHOOL,
    EXPERIENCE_COMPANY,
    EXPERIENCE_CONTAINER,
    EXPERIENCE_DATERANGE,
    EXPERIENCE_ITEM,
    EXPERIENCE_TITLE,
    FULL_NAME,
    HEADLINE,
    LOCATION,
    SEE_MORE_BUTTONS,
)
from .utils import check_robots_txt, exponential_backoff, polite_delay
from .writer import ProfileRecord

LOGGER = logging.getLogger(__name__)


class ProfileScraper:
    """Encapsulates Selenium interactions for scraping profile pages."""

    def __init__(self, config: ScraperConfig, username: Optional[str] = None, password: Optional[str] = None) -> None:
        self.config = config
        self.username = username
        self.password = password

    def scrape(self, urls: List[str]) -> List[ProfileRecord]:
        """Scrape each URL and return a list of profile records."""
        driver = self._build_driver()
        records: List[ProfileRecord] = []

        try:
            login_adapter.perform_login(driver, self.username, self.password)
            for url in urls:
                LOGGER.info("Processing %s", url)
                if self.config.robots_check and not check_robots_txt(url):
                    LOGGER.warning("Skipping %s due to robots.txt policy", url)
                    continue

                record = self._scrape_with_retries(driver, url)
                if record is not None:
                    records.append(record)
                polite_delay(self.config.min_delay, self.config.max_delay)
        finally:
            driver.quit()
        return records

    def _scrape_with_retries(self, driver: WebDriver, url: str) -> Optional[ProfileRecord]:
        for attempt in range(self.config.max_retries):
            try:
                return self._scrape_single(driver, url)
            except TimeoutException as exc:
                LOGGER.warning("Timeout while scraping %s (attempt %d/%d)", url, attempt + 1, self.config.max_retries)
                if attempt + 1 == self.config.max_retries:
                    LOGGER.error("Giving up on %s after repeated timeouts: %s", url, exc)
                    return None
                self._backoff(attempt)
            except WebDriverException as exc:
                LOGGER.warning("WebDriver error for %s (attempt %d/%d): %s", url, attempt + 1, self.config.max_retries, exc)
                if attempt + 1 == self.config.max_retries:
                    LOGGER.error("Giving up on %s due to WebDriver errors", url)
                    return None
                self._backoff(attempt)
        return None

    def _backoff(self, attempt: int) -> None:
        delay = exponential_backoff(attempt, base_delay=1.0, factor=self.config.backoff_factor)
        LOGGER.info("Backing off for %.2f seconds", delay)
        polite_delay(delay, delay)

    def _scrape_single(self, driver: WebDriver, url: str) -> ProfileRecord:
        driver.get(url)
        wait = WebDriverWait(driver, 15)
        self._wait_for_profile(wait)
        self._expand_sections(driver)

        full_name = self._extract_text(wait, FULL_NAME)
        if not full_name:
            LOGGER.warning("Full name missing; profile might be private or inaccessible: %s", url)
            return ProfileRecord(
                profile_url=url,
                scraped_at=self._timestamp(),
            )

        headline = self._extract_text(wait, HEADLINE)
        location = self._extract_text(wait, LOCATION)
        about = self._extract_text(wait, ABOUT)

        experience = self._extract_experience(driver)
        current_company = experience[0]["company"] if experience else ""
        current_title = experience[0]["title"] if experience else ""

        education = self._extract_education(driver)

        record = ProfileRecord(
            full_name=full_name,
            headline=headline,
            location=location,
            about=about,
            current_company=current_company,
            current_title=current_title,
            experience=experience,
            education=education,
            profile_url=url,
            scraped_at=self._timestamp(),
        )
        LOGGER.debug("Extracted record: %s", record)
        return record

    def _extract_text(self, wait: WebDriverWait, locator: tuple) -> str:
        try:
            element = wait.until(EC.presence_of_element_located(locator))
            text = element.text.strip()
            return text
        except TimeoutException:
            return ""

    def _extract_experience(self, driver: WebDriver) -> List[dict]:
        container = self._wait_for_section(driver, EXPERIENCE_CONTAINER)
        if container is None:
            return []

        items = container.find_elements(*EXPERIENCE_ITEM)
        experience_list: List[dict] = []
        for item in items:
            company = self._child_text(item, EXPERIENCE_COMPANY)
            title = self._child_text(item, EXPERIENCE_TITLE)
            date_range = self._child_text(item, EXPERIENCE_DATERANGE)
            if any([company, title, date_range]):
                experience_list.append(
                    {"company": company, "title": title, "date_range": date_range}
                )
        return experience_list

    def _extract_education(self, driver: WebDriver) -> List[dict]:
        container = self._wait_for_section(driver, EDUCATION_CONTAINER)
        if container is None:
            return []

        items = container.find_elements(*EDUCATION_ITEM)
        education_list: List[dict] = []
        for item in items:
            school = self._child_text(item, EDUCATION_SCHOOL)
            degree = self._child_text(item, EDUCATION_DEGREE)
            date_range = self._child_text(item, EDUCATION_DATERANGE)
            if any([school, degree, date_range]):
                education_list.append(
                    {"school": school, "degree": degree, "date_range": date_range}
                )
        return education_list

    @staticmethod
    def _child_text(element, locator: tuple) -> str:
        try:
            child = element.find_element(*locator)
            return child.text.strip()
        except Exception:  # noqa: BLE001
            return ""

    @staticmethod
    def _timestamp() -> str:
        return datetime.now(timezone.utc).isoformat()

    def _wait_for_profile(self, wait: WebDriverWait) -> None:
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        try:
            wait.until(EC.presence_of_element_located(FULL_NAME))
        except TimeoutException:
            LOGGER.debug("Full name not immediately available; continuing cautiously.")

    def _expand_sections(self, driver: WebDriver) -> None:
        buttons = driver.find_elements(*SEE_MORE_BUTTONS)
        for button in buttons:
            if button.get_attribute("aria-expanded") == "false":
                try:
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", button)
                    time.sleep(0.5)
                    button.click()
                    time.sleep(0.5)
                except Exception as exc:  # noqa: BLE001
                    LOGGER.debug("Could not expand section: %s", exc)

    def _wait_for_section(self, driver: WebDriver, locator: tuple, timeout: int = 5):
        try:
            wait = WebDriverWait(driver, timeout)
            return wait.until(EC.presence_of_element_located(locator))
        except TimeoutException:
            return None

    def _build_driver(self) -> WebDriver:
        options = Options()
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-gpu")
        if self.config.headless:
            options.add_argument("--headless=new")
        if self.config.chrome_binary:
            options.binary_location = str(self.config.chrome_binary)

        service_kwargs = {}
        if self.config.chrome_driver_path:
            service_kwargs["executable_path"] = str(self.config.chrome_driver_path)
        service = Service(**service_kwargs) if service_kwargs else Service()

        driver = webdriver.Chrome(options=options, service=service)
        driver.set_page_load_timeout(30)
        return driver

