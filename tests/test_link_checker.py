import pytest

from app.link_checker import check_page_links


class FakeResponse:
    def __init__(self, status, headers=None):
        self.status = status
        self.headers = headers or {}


class FakeRequest:
    def __init__(self, responses):
        self.responses = responses
        self.calls = []

    def get(self, url, **kwargs):
        self.calls.append((url, kwargs))
        result = self.responses[url]
        if isinstance(result, Exception):
            raise result
        return result


class FakePage:
    url = "https://public.example/start"

    def __init__(self, responses):
        self.request = FakeRequest(responses)


def test_detects_broken_http_link(monkeypatch):
    monkeypatch.setattr("app.link_checker.validate_target_url", lambda url: url)
    page = FakePage({
        "https://public.example/missing": FakeResponse(404),
    })

    result = check_page_links(
        page,
        [{"text": "Missing page", "attributes": {"href": "/missing"}}],
    )

    assert result["links_checked"] == 1
    assert result["broken_links_found"] == 1
    assert result["broken_links"][0]["http_status"] == 404
    assert result["broken_links"][0]["reason"] == "HTTP 404"


def test_accepts_successful_link_and_ignores_non_http_links(monkeypatch):
    monkeypatch.setattr("app.link_checker.validate_target_url", lambda url: url)
    page = FakePage({
        "https://public.example/ok": FakeResponse(200),
    })

    result = check_page_links(
        page,
        [
            {"text": "OK", "attributes": {"href": "/ok"}},
            {"text": "Email", "attributes": {"href": "mailto:test@example.com"}},
            {"text": "Same page", "attributes": {"href": "#section"}},
        ],
    )

    assert result["links_checked"] == 1
    assert result["broken_links"] == []


def test_validates_redirect_destination_before_request(monkeypatch):
    checked = []

    def fake_validate(url):
        checked.append(url)
        if url == "http://127.0.0.1/admin":
            raise ValueError("Private or reserved IP addresses are not allowed.")
        return url

    monkeypatch.setattr("app.link_checker.validate_target_url", fake_validate)
    page = FakePage({
        "https://public.example/redirect": FakeResponse(
            302, {"location": "http://127.0.0.1/admin"}
        ),
    })

    result = check_page_links(
        page,
        [{"text": "Redirect", "attributes": {"href": "/redirect"}}],
    )

    assert checked == [
        "https://public.example/redirect",
        "http://127.0.0.1/admin",
    ]
    assert len(page.request.calls) == 1
    assert result["broken_links_found"] == 1
    assert "Blocked unsafe target" in result["broken_links"][0]["reason"]


def test_deduplicates_links_and_enforces_limit(monkeypatch):
    monkeypatch.setattr("app.link_checker.validate_target_url", lambda url: url)
    page = FakePage({
        "https://public.example/a": FakeResponse(200),
        "https://public.example/b": FakeResponse(200),
    })

    result = check_page_links(
        page,
        [
            {"text": "A", "attributes": {"href": "/a"}},
            {"text": "A again", "attributes": {"href": "/a"}},
            {"text": "B", "attributes": {"href": "/b"}},
        ],
        max_links=1,
    )

    assert result["links_checked"] == 1
    assert len(page.request.calls) == 1
