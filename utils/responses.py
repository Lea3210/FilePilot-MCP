
from typing import Any, TypedDict


class SuccessResponse(TypedDict):
    success: bool
    message: str
    data: Any


class ErrorData(TypedDict):
    error_code: str


class ErrorResponse(TypedDict):
    success: bool
    message: str
    data: dict[str, Any]


def success_response(
    message: str,
    data: Any = None
) -> SuccessResponse:
    return {
        "success": True,
        "message": message,
        "data": data
    }


def error_response(
    message: str,
    data: Any = None,
    error_code: str = "INTERNAL_ERROR"
) -> ErrorResponse:
    if data is None:
        data = {}

    elif not isinstance(data, dict):
        data = {"details": data}

    return {
        "success": False,
        "message": message,
        "data": {
            **data,
            "error_code": error_code
        }
    }
