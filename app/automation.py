
from pathlib import Path
from uuid import uuid4

from playwright.sync_api import sync_playwright


REPORT_DIR = Path("reports")
REPORT_DIR.mkdir(exist_ok=True)


def extract_elements(page, selector: str) -> list:
    """
    Extract structured information about matching HTML elements.
    """

    return page.locator(selector).evaluate_all(
        """
        elements => elements.map(element => {
            const style = window.getComputedStyle(element);
            const rect = element.getBoundingClientRect();

            const visible = (
                style.display !== "none" &&
                style.visibility !== "hidden" &&
                style.visibility !== "collapse" &&
                style.opacity !== "0" &&
                rect.width > 0 &&
                rect.height > 0 &&
                element.getClientRects().length > 0
            );

            const attributes = {};

            for (const attribute of element.attributes) {
                attributes[attribute.name] = attribute.value;
            }

            const visibleText = (element.innerText || "").trim();
            const inputValue = (element.value || "").trim();
            const ariaLabel = (
                element.getAttribute("aria-label") || ""
            ).trim();

            const text = visibleText || inputValue || ariaLabel;

            const enabled = (
                !element.matches(":disabled") &&
                element.getAttribute("aria-disabled") !== "true"
            );

            return {
                tag: element.tagName.toLowerCase(),
                text: text,
                attributes: attributes,
                visible: visible,
                enabled: enabled
            };
        })
        """
    )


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

            # Structured element detection
            buttons = extract_elements(page, "button")
            links = extract_elements(page, "a")
            inputs = extract_elements(page, "input")
            textareas = extract_elements(page, "textarea")
            selects = extract_elements(page, "select")

            # Preserve existing screenshot functionality
            page.screenshot(
                path=str(screenshot_path),
                full_page=True
            )

            result = {
                "run_id": run_id,
                "url": url,
                "title": title,
                "http_status": response.status if response else None,

                # Existing count fields retained for compatibility
                "buttons_found": len(buttons),
                "links_found": len(links),
                "inputs_found": len(inputs),

                # New structured element information
                "elements": {
                    "buttons": buttons,
                    "links": links,
                    "inputs": inputs,
                    "textareas": textareas,
                    "selects": selects
                },

                "console_errors": console_errors,
                "page_errors": page_errors,
                "screenshot": str(screenshot_path),
                "status": "completed"
            }

            return result

        finally:
            browser.close()
