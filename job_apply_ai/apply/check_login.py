from playwright.sync_api import sync_playwright


with sync_playwright() as p:

    browser = p.chromium.launch_persistent_context(
        user_data_dir="linkedin_profile",
        headless=False
    )

    page = browser.new_page()

    page.goto(
        "https://www.linkedin.com/feed/"
    )

    page.wait_for_timeout(5000)

    print(page.title())

    input("Press Enter")

    browser.close()