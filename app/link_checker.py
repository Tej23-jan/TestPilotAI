"""Safe HTTP link checking for website inspection."""

from urllib.parse import urljoin, urlparse

from playwright.sync_api import Error as PlaywrightError

from app.security import validate_target_url


REDIRECT_STATUSES = {301, 302, 303, 307, 308}
IGNORED_SCHEMES = {"mailto", "tel", "javascript", "data", "blob"}


def check_page_links(
    page,
    links: list,
    max_links: int = 100,
    timeout_ms: int = 10000,
    max_redirects: int = 5,
) -> dict:
    """Check unique HTTP(S) links without following unvalidated redirects.

    Each redirect destination is independently validated before a request.
    Non-web links and fragment-only references are ignored.
    """
    checked_urls = set()
    broken_links = []

    for link in links:
        href = (link.get("attributes") or {}).get("href", "").strip()
        if not href or href.startswith("#"):
            continue

        target = urljoin(page.url, href)
        parsed = urlparse(target)

        if parsed.scheme.lower() in IGNORED_SCHEMES:
            continue
        if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
            continue
        if target in checked_urls:
            continue
        if len(checked_urls) >= max_links:
            break

        checked_urls.add(target)
        current_url = target
        final_status = None
        failure_reason = None

        try:
            for redirect_number in range(max_redirects + 1):
                # Validate every hop before making the request.
                validate_target_url(current_url)
                response = page.request.get(
                    current_url,
                    timeout=timeout_ms,
                    max_redirects=0,
                )
                final_status = response.status

                if final_status in REDIRECT_STATUSES:
                    location = response.headers.get("location")
                    if not location:
                        failure_reason = "Redirect response did not include a Location header."
                        break
                    if redirect_number >= max_redirects:
                        failure_reason = "Maximum redirect limit exceeded."
                        break
                    current_url = urljoin(current_url, location)
                    continue

                if final_status >= 400:
                    failure_reason = f"HTTP {final_status}"
                break
            else:
                failure_reason = "Maximum redirect limit exceeded."

        except ValueError as error:
            failure_reason = f"Blocked unsafe target: {error}"
        except PlaywrightError as error:
            failure_reason = f"Request failed: {str(error).splitlines()[0]}"

        if failure_reason:
            broken_links.append(
                {
                    "url": target,
                    "final_url": current_url,
                    "http_status": final_status,
                    "reason": failure_reason,
                    "text": link.get("text", ""),
                }
            )

    return {
        "links_checked": len(checked_urls),
        "broken_links": broken_links,
        "broken_links_found": len(broken_links),
    }
