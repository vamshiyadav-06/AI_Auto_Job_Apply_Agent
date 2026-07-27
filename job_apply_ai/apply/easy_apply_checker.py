from playwright.sync_api import sync_playwright
from database.job_repository import get_top_jobs


def has_easy_apply(url):

    with sync_playwright() as p:

        browser = p.chromium.launch_persistent_context(
            user_data_dir="linkedin_profile",
            headless=False
        )

        page = browser.new_page()

        page.goto(url)

        page.wait_for_timeout(5000)

        text = page.locator("body").inner_text()

        browser.close()

        return "Easy Apply" in text


if __name__ == "__main__":

    jobs = get_top_jobs(5)

    for job in jobs:

        print(
            f"\nChecking {job[1]}"
        )

        print(
            has_easy_apply(job[3])
        )