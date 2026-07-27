from playwright.sync_api import sync_playwright
from database.job_repository import get_top_jobs


def open_easy_apply_jobs():

    jobs = get_top_jobs(5)

    with sync_playwright() as p:

        browser = p.chromium.launch_persistent_context(
            user_data_dir="linkedin_profile",
            headless=False
        )

        page = browser.new_page()

        for job in jobs:

            title = job[1]
            company = job[2]
            url = job[3]

            print(f"\nOpening: {title} | {company}")

            page.goto(
                url,
                timeout=60000
            )

            page.wait_for_timeout(5000)

            try:

                body = page.locator(
                    "body"
                ).inner_text()

                if "Easy Apply" in body:
                    print("\nEasy Apply text found")

                if "Apply" in body:
                    print("\nApply text found")

                print("\nPAGE TITLE:")
                print(page.title())

                print("\nCURRENT URL:")
                print(page.url)

                buttons = page.locator(
                    "button"
                )

                count = buttons.count()

                print(
                    f"\nFound {count} buttons\n"
                )

                for i in range(count):

                    try:

                        text = buttons.nth(
                            i
                        ).inner_text().strip()

                        if text:

                            print(
                                f"Button {i+1}: {text}"
                            )

                    except Exception:
                        pass

                input(
                    "\nPress Enter for next job..."
                )

            except Exception as e:

                print(
                    f"Error: {e}"
                )

        browser.close()


if __name__ == "__main__":
    open_easy_apply_jobs()