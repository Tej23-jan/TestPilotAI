from pathlib import Path
from urllib.parse import urlparse
from uuid import uuid4

from playwright.sync_api import sync_playwright

from app.link_checker import check_page_links
from app.quality_checks import inspect_forms, inspect_images, inspect_metadata
from app.security import validate_target_url


REPORT_DIR = Path("reports")
REPORT_DIR.mkdir(exist_ok=True)

# These schemes are browser-local resources and do not make network requests.
SAFE_NON_NETWORK_SCHEMES = {"about", "blob", "data"}


def _guard_browser_request(route) -> None:
    """Allow only safe browser-local URLs or validated public HTTP(S) targets."""
    request_url = route.request.url
    scheme = urlparse(request_url).scheme.lower()

    if scheme in SAFE_NON_NETWORK_SCHEMES:
        route.continue_()
        return

    try:
        validate_target_url(request_url)
    except ValueError:
        route.abort("blockedbyclient")
        return

    route.continue_()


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
    # Validate before starting Chromium; the route below repeats validation
    # for every HTTP(S) request, including redirect destinations and assets.
    validate_target_url(url)

    run_id = str(uuid4())
    screenshot_path = REPORT_DIR / f"{run_id}.png"

    console_errors = []
    page_errors = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)

        page = browser.new_page(
            viewport={"width": 1366, "height": 768}
        )

        # Guard every outbound browser request, not just the initial URL.
        page.route("**/*", _guard_browser_request)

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

            # Check unique HTTP(S) anchors; each redirect hop is validated.
            link_results = check_page_links(page, links)

            # Accessibility, form structure and basic SEO metadata checks.
            image_results = inspect_images(page)
            form_results = inspect_forms(page)
            metadata_results = inspect_metadata(page)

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

                # Structured element information
                "elements": {
                    "buttons": buttons,
                    "links": links,
                    "inputs": inputs,
                    "textareas": textareas,
                    "selects": selects
                },

                # New broken-link inspection fields
                **link_results,
                **image_results,
                **form_results,
                "seo": metadata_results,

                "console_errors": console_errors,
                "page_errors": page_errors,
                "screenshot": str(screenshot_path),
                "status": "completed"
            }

            return result

        finally:
            browser.close()
