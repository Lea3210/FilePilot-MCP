import time

import pytest

from utils.responses import success_response, error_response
from utils.timeouts import create_deadline, check_timeout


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
        "data": {"error_code": "INTERNAL_ERROR"}
    }


def test_error_response_keeps_dict_data():
    result = error_response("Failed.", {"path": "docs"}, error_code="NOT_FOUND")

    assert result["data"] == {"path": "docs", "error_code": "NOT_FOUND"}


def test_error_response_wraps_non_dict_data():
    result = error_response("Failed.", ["a", "b"], error_code="INVALID_INPUT")

    assert result["data"] == {
        "details": ["a", "b"],
        "error_code": "INVALID_INPUT"
    }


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
