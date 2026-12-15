
from pathlib import Path
from uuid import uuid4

from playwright.sync_api import sync_playwright


REPORT_DIR = Path("reports")
REPORT_DIR.mkdir(exist_ok=True)


def inspect_website(url: str) -> dict:
    run_id = str(uuid4())

    screenshot_path = REPORT_DIR / f"{run_id}.png"

    console_errors = []
    page_errors = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)

        page = browser.new_page(
            viewport={"width": 1366, "height": 768}
        )

        page.on(
            "console",
            lambda message: console_errors.append(message.text)
            if message.type == "error"
            else None
        )

        page.on(
            "pageerror",
            lambda error: page_errors.append(str(error))
        )

        try:
            response = page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=20000
            )

            title = page.title()

            buttons = page.locator("button").count()
            links = page.locator("a").count()
            inputs = page.locator("input").count()

            page.screenshot(
                path=str(screenshot_path),
                full_page=True
            )

            result = {
                "run_id": run_id,
                "url": url,
                "title": title,
                "http_status": response.status if response else None,
                "buttons_found": buttons,
                "links_found": links,
                "inputs_found": inputs,
                "console_errors": console_errors,
                "page_errors": page_errors,
                "screenshot": str(screenshot_path),
                "status": "completed"
            }

            return result

        finally:
            browser.close()
