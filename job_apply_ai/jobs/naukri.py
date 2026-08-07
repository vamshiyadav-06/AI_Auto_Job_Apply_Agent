"""Collect recent Naukri listings without submitting any applications."""

import re
from urllib.parse import quote_plus, urljoin

from playwright.sync_api import sync_playwright

from database.job_repository import save_job


RECENT_POSTED_PATTERN = re.compile(
    r"(?:just now|today|\b(?:[0-9]|[1-4][0-9])\s*(?:hour|hr)s?\s*ago\b|\b1\s*day\s*ago\b)",
    re.IGNORECASE,
)


def _search_url(keywords, location):
    query = quote_plus(keywords.strip())
    place = quote_plus(location.strip())
    return f"https://www.naukri.com/{query.replace('+', '-')}-jobs-in-{place.replace('+', '-')}?jobAge=2&sortBy=date"


def _text(locator):
    try:
        return (locator.first.inner_text(timeout=2_000) or "").strip()
    except Exception:
        return ""


def _first_text(card, selectors):
    for selector in selectors:
        value = _text(card.locator(selector))
        if value:
            return value
    return ""


def _description(page):
    for selector in ("section.job-desc", "div.styles_JDC__dang-inner-html", "div[class*='job-desc']"):
        value = _text(page.locator(selector))
        if value:
            return value
    return ""


def search_jobs(keywords, location, max_results=25):
    """Save Naukri roles explicitly labelled as posted within the last 48 hours."""
    saved_count = 0
    seen_urls = set()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1800})
        page.goto(_search_url(keywords, location), wait_until="domcontentloaded", timeout=60_000)
        page.wait_for_timeout(2_000)

        cards = page.locator("article.jobTuple, div.srp-jobtuple-wrapper")
        for index in range(min(cards.count(), max_results)):
            card = cards.nth(index)
            title_link = card.locator("a.title, a[href*='job-listings']").first
            url = urljoin(page.url, title_link.get_attribute("href") or "")
            title = _text(title_link)
            company = _first_text(card, ("a.comp-name", "a[class*='comp']", "span[class*='comp']"))
            posted_at = _first_text(card, ("span.job-post-day", "span.job-post-date", "span[class*='job-post']"))

            card_text = _text(card)
            match = RECENT_POSTED_PATTERN.search(posted_at or card_text)
            posted_at = posted_at or (match.group(0) if match else "")
            if not title or not url or url in seen_urls or not match:
                continue

            seen_urls.add(url)
            description = ""
            try:
                detail_page = browser.new_page()
                detail_page.goto(url, wait_until="domcontentloaded", timeout=30_000)
                description = _description(detail_page)
                detail_page.close()
            except Exception:
                pass

            save_job(title, company, url, source="Naukri", posted_at=posted_at, description=description)
            saved_count += 1

        browser.close()

    return saved_count
