"""Accessibility, form and SEO metadata inspection helpers."""


def inspect_images(page) -> dict:
    """Return image inventory and images with missing or blank alt text."""
    images = page.locator("img").evaluate_all(
        """elements => elements.map((image, index) => ({
            index,
            src: image.getAttribute("src") || image.currentSrc || "",
            alt: image.getAttribute("alt"),
            has_alt: image.hasAttribute("alt"),
            visible: (() => {
                const style = window.getComputedStyle(image);
                const rect = image.getBoundingClientRect();
                return style.display !== "none" &&
                    style.visibility !== "hidden" &&
                    rect.width > 0 && rect.height > 0;
            })()
        }))"""
    )
    missing = [image for image in images if not image["has_alt"]]
    empty_alt = [
        image for image in images
        if image["has_alt"] and not (image["alt"] or "").strip()
    ]
    return {
        "images_checked": len(images),
        "images_missing_alt": missing,
        "images_missing_alt_count": len(missing),
        "images_empty_alt": empty_alt,
        "images_empty_alt_count": len(empty_alt),
    }


def inspect_forms(page) -> dict:
    """Extract forms and their controls without submitting or changing them."""
    forms = page.locator("form").evaluate_all(
        """forms => forms.map((form, formIndex) => ({
            index: formIndex,
            action: form.getAttribute("action") || "",
            method: (form.getAttribute("method") || "get").toLowerCase(),
            name: form.getAttribute("name") || "",
            id: form.id || "",
            fields: Array.from(form.querySelectorAll(
                "input, textarea, select, button"
            )).map((field, fieldIndex) => ({
                index: fieldIndex,
                tag: field.tagName.toLowerCase(),
                type: (field.getAttribute("type") ||
                    (field.tagName.toLowerCase() === "button" ? "submit" : "")
                ).toLowerCase(),
                name: field.getAttribute("name") || "",
                id: field.id || "",
                label: Array.from(field.labels || [])
                    .map(label => (label.innerText || "").trim())
                    .filter(Boolean).join(" "),
                placeholder: field.getAttribute("placeholder") || "",
                required: field.required === true,
                disabled: field.matches(":disabled")
            }))
        }))"""
    )
    return {
        "forms_found": len(forms),
        "form_fields_found": sum(len(form["fields"]) for form in forms),
        "forms": forms,
    }


def inspect_metadata(page) -> dict:
    """Inspect basic page metadata and flag common SEO omissions."""
    metadata = page.evaluate(
        """() => {
            const description = document.querySelector(
                'meta[name="description"]'
            )?.getAttribute("content") || "";
            const canonical = document.querySelector(
                'link[rel="canonical"]'
            )?.getAttribute("href") || "";
            const title = document.title || "";
            return {
                title,
                title_length: title.trim().length,
                description: description.trim(),
                description_length: description.trim().length,
                canonical_url: canonical,
                language: document.documentElement.getAttribute("lang") || "",
                viewport: document.querySelector(
                    'meta[name="viewport"]'
                )?.getAttribute("content") || ""
            };
        }"""
    )
    issues = []
    if not metadata["title"].strip():
        issues.append({"code": "missing_title", "message": "Page title is missing."})
    elif metadata["title_length"] < 10 or metadata["title_length"] > 60:
        issues.append({
            "code": "title_length",
            "message": "Page title is outside the suggested 10–60 character range.",
        })
    if not metadata["description"]:
        issues.append({
            "code": "missing_description",
            "message": "Meta description is missing.",
        })
    elif metadata["description_length"] < 50 or metadata["description_length"] > 160:
        issues.append({
            "code": "description_length",
            "message": "Meta description is outside the suggested 50–160 character range.",
        })
    if not metadata["language"]:
        issues.append({
            "code": "missing_language",
            "message": "HTML language attribute is missing.",
        })
    if not metadata["viewport"]:
        issues.append({
            "code": "missing_viewport",
            "message": "Viewport metadata is missing.",
        })
    metadata["issues"] = issues
    metadata["issues_found"] = len(issues)
    return metadata
