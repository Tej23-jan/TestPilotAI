"""URL validation and outbound-address checks for website scans."""

import ipaddress
import socket
from urllib.parse import urlparse


BLOCKED_HOSTNAMES = {
    "localhost",
    "localhost.localdomain",
}


def validate_target_url(url: str) -> str:
    """Validate an HTTP(S) URL and reject hosts resolving to non-public IPs.

    Every returned DNS address must be globally routable. The browser also
    applies this check to each HTTP(S) request, including redirects and
    subresources.
    """
    try:
        parsed = urlparse(url)
        port = parsed.port
    except ValueError as error:
        raise ValueError("The target URL is malformed.") from error

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are supported.")

    if not parsed.hostname:
        raise ValueError("A valid hostname is required.")

    if parsed.username or parsed.password:
        raise ValueError("URLs containing credentials are not allowed.")

    hostname = parsed.hostname.rstrip(".").lower()

    if (
        hostname in BLOCKED_HOSTNAMES
        or hostname.endswith((".local", ".internal", ".localhost"))
    ):
        raise ValueError("Local network targets are not allowed.")

    try:
        literal_ip = ipaddress.ip_address(hostname)
    except ValueError:
        literal_ip = None

    if literal_ip is not None:
        if not literal_ip.is_global:
            raise ValueError("Private or reserved IP addresses are not allowed.")
        return url

    try:
        addresses = socket.getaddrinfo(
            hostname,
            port or (443 if parsed.scheme == "https" else 80),
            type=socket.SOCK_STREAM,
        )
    except (OSError, socket.gaierror) as error:
        raise ValueError("The target hostname could not be resolved safely.") from error

    if not addresses:
        raise ValueError("The target hostname did not resolve to an IP address.")

    for address_info in addresses:
        try:
            resolved_ip = ipaddress.ip_address(address_info[4][0])
        except (ValueError, IndexError, TypeError) as error:
            raise ValueError("The target hostname returned an invalid IP address.") from error

        if not resolved_ip.is_global:
            raise ValueError("The hostname resolves to a private or reserved IP address.")

    return url
