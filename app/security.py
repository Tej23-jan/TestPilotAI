
from urllib.parse import urlparse
import ipaddress


def validate_target_url(url: str) -> str:
    """Validate a website URL before browser automation."""

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are supported.")

    if not parsed.hostname:
        raise ValueError("A valid hostname is required.")

    if parsed.username or parsed.password:
        raise ValueError("URLs containing credentials are not allowed.")

    hostname = parsed.hostname.lower()

    blocked_names = {
        "localhost",
        "localhost.localdomain",
    }

    if hostname in blocked_names or hostname.endswith(
        (".local", ".internal", ".localhost")
    ):
        raise ValueError("Local network targets are not allowed.")

    try:
        ip = ipaddress.ip_address(hostname)

        if not ip.is_global:
            raise ValueError("Private or reserved IP addresses are not allowed.")

    except ValueError as error:
        if str(error).startswith("Private or reserved"):
            raise

    return url
