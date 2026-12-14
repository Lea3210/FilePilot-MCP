import time

import pytest

from utils import error_codes
from utils.error_codes import classify_error_message, get_hint
from utils.responses import success_response, error_response
from utils.timeouts import (
    DEFAULT_TIMEOUT_SECONDS,
    create_deadline,
    check_timeout,
    get_timeout_seconds
)


# Responses

def test_success_response():
    result = success_response("Done.", {"count": 3})

    assert result == {
        "success": True,
        "message": "Done.",
        "data": {"count": 3}
    }


def test_success_response_without_data():
    result = success_response("Done.")

    assert result["success"] is True
    assert result["data"] is None


def test_error_response_default_code():
    result = error_response("Failed.")

    assert result == {
        "success": False,
        "message": "Failed.",
        "data": {
            "error_code": "INTERNAL_ERROR",
            "hint": get_hint("INTERNAL_ERROR")
        }
    }


def test_error_response_keeps_dict_data():
    result = error_response("Failed.", {"path": "docs"}, error_code="NOT_FOUND")

    assert result["data"]["path"] == "docs"
    assert result["data"]["error_code"] == "NOT_FOUND"
    assert result["data"]["hint"] == get_hint("NOT_FOUND")


def test_error_response_wraps_non_dict_data():
    result = error_response("Failed.", ["a", "b"], error_code="INVALID_INPUT")

    assert result["data"]["details"] == ["a", "b"]
    assert result["data"]["error_code"] == "INVALID_INPUT"


def test_error_response_custom_hint():
    result = error_response("Failed.", error_code="TIMEOUT", hint="Try again.")

    assert result["data"]["hint"] == "Try again."


# Error codes

@pytest.mark.parametrize("code", [
    error_codes.INVALID_INPUT,
    error_codes.NOT_FOUND,
    error_codes.PERMISSION_DENIED,
    error_codes.TIMEOUT,
    error_codes.APPROVAL_REQUIRED,
    error_codes.INTERNAL_ERROR,
])
def test_every_error_code_has_hint(code):
    assert code in error_codes.ERROR_HINTS
    assert get_hint(code)


def test_unknown_error_code_gets_default_hint():
    assert get_hint("SOMETHING_ELSE") == get_hint(error_codes.INTERNAL_ERROR)


@pytest.mark.parametrize("message, expected", [
    ("Directory does not exist", error_codes.NOT_FOUND),
    ("File not found", error_codes.NOT_FOUND),
    ("Search query cannot be empty", error_codes.INVALID_INPUT),
    ("Path is not a directory", error_codes.INVALID_INPUT),
    ("Page must be a positive integer", error_codes.INVALID_INPUT),
    ("Access outside the allowed directory is not permitted.", error_codes.INVALID_INPUT),
    ("Organization requires explicit approval.", error_codes.APPROVAL_REQUIRED),
    ("Approval must be a boolean value.", error_codes.INVALID_INPUT),
    ("Something strange happened", error_codes.INTERNAL_ERROR),
])
def test_classify_error_message(message, expected):
    assert classify_error_message(message) == expected


# Timeouts

def test_create_deadline_in_future():
    assert create_deadline(5) > time.monotonic()


@pytest.mark.parametrize("value", [0, -1, 1.5, "10", True])
def test_create_deadline_rejects_invalid_values(value):
    with pytest.raises(ValueError):
        create_deadline(value)


def test_check_timeout_before_deadline():
    check_timeout(time.monotonic() + 10)


def test_check_timeout_after_deadline():
    with pytest.raises(TimeoutError):
        check_timeout(time.monotonic() - 1)


def test_create_deadline_uses_configured_timeout(monkeypatch):
    monkeypatch.setenv("FILEPILOT_TIMEOUT_SECONDS", "120")

    deadline = create_deadline()

    assert deadline - time.monotonic() > 100


def test_timeout_default_when_not_set(monkeypatch):
    monkeypatch.delenv("FILEPILOT_TIMEOUT_SECONDS", raising=False)

    assert get_timeout_seconds() == DEFAULT_TIMEOUT_SECONDS


def test_timeout_from_environment(monkeypatch):
    monkeypatch.setenv("FILEPILOT_TIMEOUT_SECONDS", "90")

    assert get_timeout_seconds() == 90


@pytest.mark.parametrize("value", ["abc", "0", "-5", "601", "1.5", "  "])
def test_timeout_invalid_environment_uses_default(monkeypatch, value):
    monkeypatch.setenv("FILEPILOT_TIMEOUT_SECONDS", value)

    assert get_timeout_seconds() == DEFAULT_TIMEOUT_SECONDS
