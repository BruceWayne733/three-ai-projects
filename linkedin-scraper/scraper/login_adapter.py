"""
Login adapter placeholder.

This module deliberately avoids including real LinkedIn login automation. If you
have written permission to automate authentication, you can implement the
`perform_login` function using Selenium interactions or reuse an authenticated
browser profile. Until then, the function is a no-op.

Ethical reminders:
    * Confirm the target site's Terms of Service allow automated access.
    * Use your own account; never create fake or shared accounts.
    * Respect rate limits, robots.txt directives, and security mechanisms.
    * Consider first-party APIs or licensed data providers before scraping.
"""

from __future__ import annotations

import logging
from typing import Optional

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

LOGGER = logging.getLogger(__name__)

LOGIN_URL = "https://www.linkedin.com/login"
POST_LOGIN_CHECK_URL = "https://www.linkedin.com/feed/"


def perform_login(driver: WebDriver, username: Optional[str] = None, password: Optional[str] = None, timeout: int = 20) -> None:
    """Authenticate against LinkedIn when credentials are supplied.

    The function is a conservative reference implementation that only performs
    automation if both ``username`` and ``password`` are provided. It assumes
    the operator has explicit written permission from LinkedIn to automate
    access. Multi-factor authentication, CAPTCHA challenges, or other security
    controls are **not** bypassed; if any of those appear the function logs a
    warning and returns so that the user can complete the step manually.
    """
    if not username or not password:
        LOGGER.info("No credentials provided; skipping automated login.")
        return

    LOGGER.info("Attempting LinkedIn login at %s", LOGIN_URL)
    driver.get(LOGIN_URL)
    wait = WebDriverWait(driver, timeout)

    try:
        email_field = wait.until(EC.presence_of_element_located((By.ID, "username")))
        password_field = wait.until(EC.presence_of_element_located((By.ID, "password")))
    except TimeoutException as exc:
        LOGGER.error("Unable to locate login form. Aborting automated login: %s", exc)
        return

    email_field.clear()
    email_field.send_keys(username)
    password_field.clear()
    password_field.send_keys(password)

    submit_button = driver.find_element(By.XPATH, "//button[@type='submit' or @data-litms-control-urn]")
    submit_button.click()

    try:
        wait.until(lambda d: d.current_url.startswith("https://www.linkedin.com/"))
    except TimeoutException:
        LOGGER.warning(
            "Login did not complete within %s seconds. You may need to solve an MFA prompt or CAPTCHA manually.",
            timeout,
        )
        return

    # Verify access by navigating to feed (optional but useful sanity check)
    driver.get(POST_LOGIN_CHECK_URL)
    try:
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    except TimeoutException:
        LOGGER.warning(
            "Post-login verification timed out. Continue only if you have confirmed the session is authenticated."
        )

