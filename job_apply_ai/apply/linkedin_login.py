from playwright.sync_api import sync_playwright


def login():

    with sync_playwright() as p:

        browser = p.chromium.launch_persistent_context(
            user_data_dir="linkedin_profile",
            headless=False
        )

        page = browser.new_page()

        page.goto(
            "https://www.linkedin.com/login"
        )

        print(
            "\nLogin manually."
        )

        input(
            "\nAfter login press Enter..."
        )

        browser.close()


if __name__ == "__main__":
    login()