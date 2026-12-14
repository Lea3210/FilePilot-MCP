
import time


DEFAULT_TIMEOUT_SECONDS: int = 30


def create_deadline(
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS
) -> float:
    """Creates a deadline for a long-running operation."""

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
