"""Resilient Naukri live-job collection with actionable failure reasons."""

import logging
import json
import re
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from urllib.parse import quote_plus, urljoin

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError, sync_playwright

from ai.matcher import extract_skills

LOGGER = logging.getLogger(__name__)
RECENT_POSTED = re.compile(r"(?:just now|today|\b(?:[0-9]|[1-4][0-9])\s*(?:hours?|hrs?)\s*ago\b|\b1\s*day\s*ago\b)", re.I)


class LiveSearchError(Exception):
    """A user-displayable Naukri live-search failure."""


@dataclass
class LiveSearchResult:
    jobs: list[dict] = field(default_factory=list)
    logs: list[str] = field(default_factory=list)
    elapsed_seconds: float = 0.0


def _first(locator_candidates):
    for locator in locator_candidates:
        try:
            if locator.count():
                return locator.first
        except Exception:
            continue
    return None


def _text(locator):
    try:
        return (locator.inner_text(timeout=2_000) or "").strip()
    except Exception:
        return ""


def _from_card(card, selectors):
    locator = _first([card.locator(selector) for selector in selectors])
    return _text(locator) if locator else ""


def _job_cards(page):
    for selector in ("article.jobTuple", "div.srp-jobtuple-wrapper", "article"):
        locator = page.locator(selector)
        try:
            if locator.count():
                return locator
        except Exception:
            continue
    return None


def _experience_matches(experience_text, candidate_years):
    values = [float(value) for value in re.findall(r"\d+(?:\.\d+)?", experience_text or "")]
    if not values:
        return True
    if len(values) > 1:
        return values[0] <= candidate_years <= values[1]
    return candidate_years >= values[0]


def _location_matches(job_location, preferred_location):
    if not job_location:
        return True
    wanted = {part.strip().lower() for part in preferred_location.split(",") if part.strip()}
    actual = job_location.lower()
    return not wanted or "remote" in actual or any(place in actual for place in wanted)


def _search_url(keywords, location, experience_years):
    role = quote_plus(keywords.strip()).replace("+", "-")
    place = quote_plus(location.strip()).replace("+", "-")
    return f"https://www.naukri.com/{role}-jobs-in-{place}?jobAge=2&experience={int(experience_years)}&sortBy=date"


def _failure_reason(page):
    body = _text(page.locator("body"))[:12_000].lower()
    if "captcha" in body or "verify you are human" in body:
        return "CAPTCHA detected. Complete it in the visible browser, then refresh the live jobs."
    if "sign in" in body and "login" in body:
        return "Naukri login is required before these results can be collected."
    return "Naukri selectors may have changed; no job cards were found."


def _job_description(browser, url):
    detail = browser.new_page()
    try:
        detail.goto(url, wait_until="domcontentloaded", timeout=30_000)
        if "captcha" in _text(detail.locator("body")).lower():
            return ""
        return _from_card(detail, ("section.job-desc", "div.styles_JDC__dang-inner-html", "div[class*='job-desc']", "#jobDescription"))
    except Exception:
        return ""
    finally:
        detail.close()


def _collect_live_jobs(keywords, location, experience_years, max_results=25, headless=False):
    """Fetch, validate, and return Naukri jobs without writing to a database."""
    started = time.perf_counter()
    result = LiveSearchResult()

    def log(message):
        LOGGER.info(message)
        result.logs.append(message)

    url = _search_url(keywords, location, experience_years)
    log(f"Search URL: {url}")
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=headless)
            log("Browser launched")
            page = browser.new_page(viewport={"width": 1440, "height": 1600})
            page.goto("https://www.naukri.com/", wait_until="domcontentloaded", timeout=60_000)

            # Try semantic controls first, then use the stable URL as a fallback.
            search_box = _first([
                page.get_by_role("textbox", name=re.compile("skills|designation|company", re.I)),
                page.locator("input[placeholder*='skills' i]"),
                page.locator("input[name='keyword']"),
            ])
            if search_box:
                search_box.fill(keywords)
                location_box = _first([
                    page.get_by_role("textbox", name=re.compile("location", re.I)),
                    page.locator("input[placeholder*='location' i]"),
                ])
                if location_box:
                    location_box.fill(location)
                button = _first([page.get_by_role("button", name=re.compile("search", re.I)), page.get_by_text("Search", exact=True)])
                if button:
                    button.click()
                    page.wait_for_load_state("domcontentloaded")
            page.goto(url, wait_until="domcontentloaded", timeout=60_000)
            page.wait_for_timeout(2_000)

            cards = _job_cards(page)
            card_count = cards.count() if cards else 0
            log(f"Number of job cards found: {card_count}")
            if not card_count:
                raise LiveSearchError(_failure_reason(page))

            seen_urls = set()
            for index in range(min(card_count, max_results)):
                card = cards.nth(index)
                card_text = _text(card)
                if "expired" in card_text.lower():
                    continue
                title_link = _first([card.locator("a.title"), card.locator("a[href*='job-listings']"), card.get_by_role("link")])
                title = _text(title_link) if title_link else ""
                apply_url = urljoin(page.url, title_link.get_attribute("href") or "") if title_link else ""
                posted_match = RECENT_POSTED.search(card_text)
                job_location = _from_card(card, ("span.locWdth", "span[class*='loc']", "li.location"))
                experience_required = _from_card(card, ("span.expwdth", "span[class*='exp']", "li.experience"))
                if (
                    not title or not apply_url or apply_url in seen_urls or not posted_match
                    or not _experience_matches(experience_required, experience_years)
                    or not _location_matches(job_location, location)
                ):
                    continue

                seen_urls.add(apply_url)
                description = _job_description(browser, apply_url)
                card_skills = extract_skills(card_text)
                result.jobs.append({
                    "title": title,
                    "company": _from_card(card, ("a.comp-name", "a[class*='comp']", "span[class*='comp']")),
                    "location": job_location or location,
                    "experience_required": experience_required,
                    "salary": _from_card(card, ("span.sal-wrap", "span[class*='sal']", "li.salary")),
                    "posted_at": posted_match.group(0),
                    "description": description,
                    "required_skills": extract_skills(f"{card_text} {description}") or card_skills,
                    "apply_url": apply_url,
                    "company_logo": (_first([card.locator("img")]).get_attribute("src") if _first([card.locator("img")]) else ""),
                    "source": "Naukri",
                })

            log(f"Number of jobs extracted: {len(result.jobs)}")
            if not result.jobs:
                raise LiveSearchError("No eligible Naukri jobs were found in the last 48 hours for the selected role, location, and experience.")
    except PlaywrightTimeoutError as error:
        raise LiveSearchError("Network error: Naukri did not respond before the timeout.") from error
    except LiveSearchError:
        raise
    except Exception as error:
        raise LiveSearchError(f"Live search failed: {error}") from error
    finally:
        # ``sync_playwright`` owns browser shutdown. Closing here happens after
        # its context manager has stopped the event loop and raises
        # "Event loop is closed" on Streamlit reruns.
        result.elapsed_seconds = round(time.perf_counter() - started, 2)
        result.logs.append(f"Time taken: {result.elapsed_seconds} seconds")

    return result


def collect_live_jobs(keywords, location, experience_years, max_results=25, headless=False):
    """Run Playwright in a fresh process so Streamlit cannot close its event loop."""
    payload = json.dumps({
        "keywords": keywords,
        "location": location,
        "experience_years": experience_years,
        "max_results": max_results,
        "headless": headless,
    })
    try:
        completed = subprocess.run(
            [sys.executable, "-m", "jobs.scraper", "--worker", payload],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise LiveSearchError("Network error: the live Naukri search timed out after 180 seconds.") from error
    try:
        message = json.loads(completed.stdout)
    except json.JSONDecodeError as error:
        detail = completed.stderr.strip() or completed.stdout.strip() or "The Naukri worker returned no details."
        raise LiveSearchError(f"Live search worker failed: {detail}") from error
    if not message.get("ok"):
        raise LiveSearchError(message.get("error", "The Naukri worker failed without a reason."))
    return LiveSearchResult(**message["result"])


if __name__ == "__main__":
    try:
        arguments = json.loads(sys.argv[sys.argv.index("--worker") + 1])
        result = _collect_live_jobs(**arguments)
        print(json.dumps({"ok": True, "result": asdict(result)}))
    except (LiveSearchError, subprocess.TimeoutExpired) as error:
        print(json.dumps({"ok": False, "error": str(error)}))
        sys.exit(1)
    except Exception as error:
        print(json.dumps({"ok": False, "error": f"Live search failed: {error}"}))
        sys.exit(1)
