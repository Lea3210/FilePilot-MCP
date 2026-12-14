
from typing import Any, TypedDict

from utils.error_codes import INTERNAL_ERROR, get_hint


class SuccessResponse(TypedDict):
    success: bool
    message: str
    data: Any


class ErrorData(TypedDict):
    error_code: str
    hint: str


class ErrorResponse(TypedDict):
    success: bool
    message: str
    data: dict[str, Any]


def success_response(
    message: str,
    data: Any = None
) -> SuccessResponse:
    """Builds a standardized success response."""

    return {
        "success": True,
        "message": message,
        "data": data
    }


def error_response(
    message: str,
    data: Any = None,
    error_code: str = INTERNAL_ERROR,
    hint: str | None = None
) -> ErrorResponse:
    """
    Builds a standardized error response.
    The data always contains an error_code and a recovery hint.
    """

    if data is None:
        data = {}

    elif not isinstance(data, dict):
        data = {"details": data}

    return {
        "success": False,
        "message": message,
        "data": {
            **data,
            "error_code": error_code,
            "hint": hint if hint is not None else get_hint(error_code)
        }
    }
