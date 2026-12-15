
import pytest

from app.security import validate_target_url


def test_valid_https_url():
    url = "https://example.com"

    assert validate_target_url(url) == url


def test_reject_localhost():
    with pytest.raises(ValueError):
        validate_target_url("http://localhost")


def test_reject_private_ip():
    with pytest.raises(ValueError):
        validate_target_url("http://192.168.1.1")


def test_reject_invalid_scheme():
    with pytest.raises(ValueError):
        validate_target_url("file:///etc/passwd")
