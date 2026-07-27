import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

from playwright.sync_api import sync_playwright
from database.job_repository import save_job


def search_jobs():

    bad_words = [
        "senior",
        "lead",
        "manager",
        "architect",
        "principal",
        "director",
        "staff"
    ]

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=False
        )

        page = browser.new_page()

        page.goto(
            "https://www.linkedin.com/jobs/search/?keywords=Python%20Developer%20OR%20Backend%20Developer%20OR%20AI%20Engineer&location=Hyderabad&f_TPR=r86400"
        )

        page.wait_for_timeout(5000)

        page.wait_for_selector(
            ".base-search-card"
        )

        job_cards = page.locator(
            ".base-search-card"
        )

        count = min(
            job_cards.count(),
            50
        )

        print(
            f"\nFound {count} jobs\n"
        )

        saved_count = 0

        for i in range(count):

            try:

                card = job_cards.nth(i)

                title = card.locator(
                    "h3"
                ).text_content().strip()

                company = card.locator(
                    "h4"
                ).text_content().strip()

                location = card.locator(
                    ".job-search-card__location"
                ).text_content().strip()

                title_lower = title.lower()

                if any(
                    word in title_lower
                    for word in bad_words
                ):
                    print(
                        f"Skipped: {title}"
                    )
                    continue

                url = ""

                links = card.locator(
                    "a"
                ).all()

                for link in links:

                    href = link.get_attribute(
                        "href"
                    )

                    if (
                        href
                        and "/jobs/view/" in href
                    ):

                        url = href
                        break

                if not url:
                    continue

                print(
                    "\n========================"
                )

                print(
                    f"TITLE: {title}"
                )

                print(
                    f"COMPANY: {company}"
                )

                print(
                    f"LOCATION: {location}"
                )

                print(
                    f"URL: {url}"
                )

                save_job(
                    title,
                    company,
                    url
                )

                saved_count += 1

            except Exception as e:

                print(
                    f"Card {i} failed: {e}"
                )

        print(
            f"\nSaved {saved_count} jobs"
        )

        input(
            "\nPress Enter to close..."
        )

        browser.close()


if __name__ == "__main__":
    search_jobs()