import os
import time


DEFAULT_TIMEOUT_SECONDS: int = 30
MAX_TIMEOUT_SECONDS: int = 600
TIMEOUT_ENV_VARIABLE: str = "FILEPILOT_TIMEOUT_SECONDS"


def get_timeout_seconds() -> int:
    """
    Returns the configured timeout for long-running operations.

    The value is read from the FILEPILOT_TIMEOUT_SECONDS environment
    variable. Missing or invalid values fall back to the default.
    """

    raw_value = os.environ.get(TIMEOUT_ENV_VARIABLE, "").strip()

    if not raw_value:
        return DEFAULT_TIMEOUT_SECONDS

    try:
        timeout_seconds = int(raw_value)
    except ValueError:
        return DEFAULT_TIMEOUT_SECONDS

    if not 1 <= timeout_seconds <= MAX_TIMEOUT_SECONDS:
        return DEFAULT_TIMEOUT_SECONDS

    return timeout_seconds


def create_deadline(timeout_seconds: int | None = None) -> float:
    """
    Creates a deadline for a long-running operation.
    Uses the configured timeout when no value is given.
    """

    if timeout_seconds is None:
        timeout_seconds = get_timeout_seconds()

    if (
        not isinstance(timeout_seconds, int)
        or isinstance(timeout_seconds, bool)
        or timeout_seconds < 1
    ):
        raise ValueError("Timeout must be a positive integer")

    return time.monotonic() + timeout_seconds


def check_timeout(deadline: float) -> None:
    """Raises TimeoutError when the operation exceeds its deadline."""

    if time.monotonic() >= deadline:
        raise TimeoutError("The operation exceeded its time limit.")
