## Ethical Selenium Scraper Demo

This project demonstrates how to build a careful, ethical, and testable scraping workflow using Selenium **without** targeting live LinkedIn pages. Instead, it ships with local HTML fixtures that mimic profile layouts so you can experiment safely.

### Legal and Ethical Guidance
- Always respect a website’s Terms of Service and robots.txt directives before scraping.
- Only access LinkedIn with your own account or an officially authorized integration; never use fake identities.
- Do not attempt to bypass rate limits, CAPTCHAs, or other protective controls.
- For production use, consider the official LinkedIn API or licensed third‑party data providers.
- This sample stops short of any login automation. A clearly marked adapter file shows where such logic **could** be added, together with the legal caveats you must acknowledge first.

### Project Layout
- `main.py` – CLI entry point that orchestrates the scrape.
- `scraper/` – Selenium configuration, profile extraction helpers, retry/delay utilities, and a login adapter placeholder.
- `fixtures/` – Three sample HTML profiles for local testing (`file://` URLs).
- `data/sample_profile_urls.txt` – Points to the fixture pages.
- `tests/` – Pytest-based sanity check that exercises the scraper against the fixtures.
- `output/` – Directory for CSV exports (created automatically).

### Quick Start
1. **Install Chrome/Chromium and the matching ChromeDriver.**
2. **Create a virtual environment** (recommended) and install dependencies:
   ```
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. **Run the sample scrape** (headless by default):
   ```
   python main.py --input data/sample_profile_urls.txt --output output/profiles.csv --headless
   ```
   Re-run with `--no-headless` to observe the browser window.

CSV files include a header row. Re-running with `--append` adds rows without rewriting the header.

### Testing Against Local Fixtures
Run the included sanity check:
```
pytest
```
If ChromeDriver is unavailable, the test is automatically skipped. When available, it verifies that the scraper reads all three fixtures and captures the expected fields.

### Adapting to Real Targets (With Permission)
- Export your authorized profile URLs to `data/sample_profile_urls.txt` (one per line). Relative filesystem paths are automatically converted to `file://` URIs; web URLs are left unchanged.
- Set environment variables before running the scraper if you received permission to automate login:
  ```
  set LINKEDIN_EMAIL=you@example.com
  set LINKEDIN_PASSWORD=yourPasswordHere
  ```
  The login adapter performs a standard form submit and stops if multi-factor or CAPTCHA challenges appear so you can complete them manually.
- Update selectors in `scraper/selectors.py` if LinkedIn’s DOM changes. The current defaults cover the common production structure as of late 2025.
- Adjust delays in `scraper/config.py` or via CLI flags to remain courteous. The defaults insert a random pause between each profile visit and back off exponentially upon transient failures.
- Retain logs describing the number of profiles and timing to document compliance with the authorization you were granted.

### robots.txt Considerations
Robots checks are **disabled by default** under the assumption you already have written permission. If you want the scraper to enforce robots rules, add `--respect-robots` when running `main.py`. For local `file://` fixtures there is no robots file, so the scraper proceeds regardless.

### Extending the Pipeline
- Swap the CSV writer for a database layer in `scraper/writer.py`.
- Integrate Structured Logging (`logging` is already configured).
- Add richer analytics by processing the structured experience/education lists.

### Reporting
When documenting your work, disclose:
- Scope of URLs scraped.
- Authentication method (if any).
- Confirmation that the activity complied with platform policies.
- Any rate-limiting or courtesy pauses used to minimize load.

This project intentionally stays within ethical boundaries while illustrating the mechanics of Selenium-based data collection. Use it responsibly.

