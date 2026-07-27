from playwright.sync_api import sync_playwright
def get_description(url):

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=True
        )

        page = browser.new_page()

        page.goto(
            url,
            timeout=60000
        )

        page.wait_for_timeout(3000)

        try:

            description = page.locator(
                ".show-more-less-html__markup"
            ).inner_text()

        except:

            description = page.locator(
                "body"
            ).inner_text()

        browser.close()

        return description