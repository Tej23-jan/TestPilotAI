
from playwright.sync_api import sync_playwright

from app.automation import extract_elements


def test_structured_element_detection():
    html = """
    <html>
        <body>
            <button id="login">Sign In</button>

            <button id="disabled" disabled>
                Disabled Button
            </button>

            <a href="/home" id="home-link">Home</a>

            <input
                id="email"
                name="email"
                type="email"
                placeholder="Enter email"
            >

            <textarea id="message">Hello</textarea>

            <select id="country">
                <option value="india">India</option>
            </select>

            <button id="hidden" style="display:none">
                Hidden Button
            </button>
        </body>
    </html>
    """

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()

        try:
            page.set_content(html)

            buttons = extract_elements(page, "button")
            links = extract_elements(page, "a")
            inputs = extract_elements(page, "input")
            textareas = extract_elements(page, "textarea")
            selects = extract_elements(page, "select")

            assert len(buttons) == 3
            assert len(links) == 1
            assert len(inputs) == 1
            assert len(textareas) == 1
            assert len(selects) == 1

            assert buttons[0]["text"] == "Sign In"
            assert buttons[0]["visible"] is True
            assert buttons[0]["enabled"] is True

            assert buttons[1]["enabled"] is False
            assert buttons[2]["visible"] is False

            assert links[0]["attributes"]["href"] == "/home"

            assert inputs[0]["attributes"]["type"] == "email"
            assert inputs[0]["attributes"]["placeholder"] == "Enter email"

            assert textareas[0]["text"] == "Hello"

            assert selects[0]["tag"] == "select"

        finally:
            browser.close()
