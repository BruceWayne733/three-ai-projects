"""Centralized CSS selectors for profile extraction.

Keeping selectors in one place makes it easier to adapt the scraper to another
layout without modifying the rest of the codebase.
"""

from selenium.webdriver.common.by import By

# Individual field selectors
FULL_NAME = (By.CSS_SELECTOR, "[data-field='full-name'], h1.text-heading-xlarge, h1.text-heading-large")
HEADLINE = (
    By.CSS_SELECTOR,
    "[data-field='headline'], div.headline, div.text-body-medium.break-words, div.pv-text-details__left-panel > div:nth-child(2)",
)
LOCATION = (
    By.CSS_SELECTOR,
    "[data-field='location'], span.location, span.text-body-small.inline.t-black--light.break-words",
)
ABOUT = (
    By.CSS_SELECTOR,
    "[data-field='about'], section#about p, section#about .summary, div[data-view-name='profile-card'] section#about div.display-flex p",
)

# Experience selectors
EXPERIENCE_CONTAINER = (
    By.CSS_SELECTOR,
    "[data-section='experience'], section#experience, section.experience-section, section.artdeco-card.pv-profile-card",
)
EXPERIENCE_ITEM = (
    By.CSS_SELECTOR,
    "[data-role='experience-item'], li.experience-item, li.artdeco-list__item.pv-entity__position-group-role-item",
)
EXPERIENCE_COMPANY = (
    By.CSS_SELECTOR,
    "[data-field='experience-company'], .experience-item__company, span.company",
)
EXPERIENCE_TITLE = (
    By.CSS_SELECTOR,
    "[data-field='experience-title'], .experience-item__title, span.title",
)
EXPERIENCE_DATERANGE = (
    By.CSS_SELECTOR,
    "[data-field='experience-dates'], .experience-item__date-range, span.date-range",
)

# Education selectors
EDUCATION_CONTAINER = (
    By.CSS_SELECTOR,
    "[data-section='education'], section#education, section.education-section, section.artdeco-card.pv-profile-card",
)
EDUCATION_ITEM = (
    By.CSS_SELECTOR,
    "[data-role='education-item'], li.education-item, li.artdeco-list__item.pv-profile-section__list-item",
)
EDUCATION_SCHOOL = (
    By.CSS_SELECTOR,
    "[data-field='education-school'], .education-item__school, span.school",
)
EDUCATION_DEGREE = (
    By.CSS_SELECTOR,
    "[data-field='education-degree'], .education-item__degree, span.degree",
)
EDUCATION_DATERANGE = (
    By.CSS_SELECTOR,
    "[data-field='education-dates'], .education-item__date-range, span.date-range",
)

# Buttons / toggles
SEE_MORE_BUTTONS = (
    By.CSS_SELECTOR,
    "button[aria-expanded='false'][aria-label*='See'][aria-label*='experience'], "
    "button[aria-expanded='false'][aria-label*='See'][aria-label*='education'], "
    "button.pv-profile-section__see-more-inline",
)

