import socket

import pytest

from app.security import validate_target_url


def _dns_result(ip_address):
    return [
        (
            socket.AF_INET,
            socket.SOCK_STREAM,
            socket.IPPROTO_TCP,
            "",
            (ip_address, 443),
        )
    ]


def test_valid_https_url(monkeypatch):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *args, **kwargs: _dns_result("93.184.216.34"),
    )
    url = "https://example.com"

    assert validate_target_url(url) == url


def test_reject_localhost():
    with pytest.raises(ValueError, match="Local network"):
        validate_target_url("http://localhost")


def test_reject_private_ip():
    with pytest.raises(ValueError, match="Private or reserved"):
        validate_target_url("http://192.168.1.1")


def test_reject_invalid_scheme():
    with pytest.raises(ValueError, match="Only HTTP and HTTPS"):
        validate_target_url("file:///etc/passwd")


def test_reject_hostname_resolving_to_private_ip(monkeypatch):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *args, **kwargs: _dns_result("127.0.0.1"),
    )

    with pytest.raises(ValueError, match="private or reserved"):
        validate_target_url("https://public-looking.example")


def test_reject_hostname_with_mixed_public_and_private_dns(monkeypatch):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *args, **kwargs: (
            _dns_result("93.184.216.34") + _dns_result("10.0.0.5")
        ),
    )

    with pytest.raises(ValueError, match="private or reserved"):
        validate_target_url("https://mixed-dns.example")


def test_reject_unresolvable_hostname(monkeypatch):
    def fail_resolution(*args, **kwargs):
        raise socket.gaierror("name resolution failed")

    monkeypatch.setattr(socket, "getaddrinfo", fail_resolution)

    with pytest.raises(ValueError, match="could not be resolved"):
        validate_target_url("https://does-not-exist.invalid")


def test_reject_malformed_port():
    with pytest.raises(ValueError, match="malformed"):
        validate_target_url("https://example.com:invalid")


def test_browser_request_guard_blocks_private_target(monkeypatch):
    from app.automation import _guard_browser_request

    class FakeRequest:
        url = "http://internal.example"

    class FakeRoute:
        request = FakeRequest()
        aborted = None
        continued = False

        def abort(self, error_code):
            self.aborted = error_code

        def continue_(self):
            self.continued = True

    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *args, **kwargs: _dns_result("10.0.0.8"),
    )
    route = FakeRoute()

    _guard_browser_request(route)

    assert route.aborted == "blockedbyclient"
    assert route.continued is False


def test_browser_request_guard_allows_browser_local_data_url():
    from app.automation import _guard_browser_request

    class FakeRequest:
        url = "data:text/plain,hello"

    class FakeRoute:
        request = FakeRequest()
        continued = False

        def abort(self, error_code):
            raise AssertionError("A data URL should not be aborted")

        def continue_(self):
            self.continued = True

    route = FakeRoute()

    _guard_browser_request(route)

    assert route.continued is True
