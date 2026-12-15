from playwright.sync_api import sync_playwright

from app.quality_checks import inspect_forms, inspect_images, inspect_metadata


def test_image_accessibility_finds_missing_and_blank_alt_text():
    html = """
    <html><body>
      <img src="/missing.png">
      <img src="/blank.png" alt="  ">
      <img src="/good.png" alt="A mountain">
    </body></html>
    """
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            page.set_content(html)
            result = inspect_images(page)
            assert result["images_checked"] == 3
            assert result["images_missing_alt_count"] == 1
            assert result["images_missing_alt"][0]["src"] == "/missing.png"
            assert result["images_empty_alt_count"] == 1
            assert result["images_empty_alt"][0]["src"] == "/blank.png"
        finally:
            browser.close()


def test_form_inspection_extracts_fields_and_labels():
    html = """
    <html><body>
      <form id="signup" action="/join" method="post">
        <label for="email">Email address</label>
        <input id="email" name="email" type="email" required>
        <textarea name="bio" placeholder="About you"></textarea>
        <button type="submit">Join</button>
      </form>
    </body></html>
    """
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            page.set_content(html)
            result = inspect_forms(page)
            assert result["forms_found"] == 1
            assert result["form_fields_found"] == 3
            assert result["forms"][0]["method"] == "post"
            assert result["forms"][0]["fields"][0]["label"] == "Email address"
            assert result["forms"][0]["fields"][0]["required"] is True
        finally:
            browser.close()


def test_metadata_inspection_reports_missing_metadata():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            page.set_content("<html><head><title>Short</title></head><body></body></html>")
            result = inspect_metadata(page)
            codes = {issue["code"] for issue in result["issues"]}
            assert "title_length" in codes
            assert "missing_description" in codes
            assert "missing_language" in codes
            assert "missing_viewport" in codes
        finally:
            browser.close()


def test_metadata_inspection_accepts_basic_valid_metadata():
    html = """
    <html lang="en"><head>
      <title>Example Company | Product and Services</title>
      <meta name="description" content="Learn about our products, services and solutions for modern teams and businesses.">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <link rel="canonical" href="https://example.com/">
    </head><body></body></html>
    """
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            page.set_content(html)
            result = inspect_metadata(page)
            assert result["issues_found"] == 0
            assert result["canonical_url"] == "https://example.com/"
        finally:
            browser.close()
