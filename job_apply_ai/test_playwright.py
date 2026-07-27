from playwright.sync_api import sync_playwright

with sync_playwright() as p:

    browser = p.chromium.launch(
        headless=False
    )

    page = browser.new_page()

    page.goto("https://www.google.com")

    print("Page Title:", page.title())

    input("\nPress Enter to close...")

    browser.close()