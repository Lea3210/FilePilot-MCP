"""Named error codes and recovery hints returned by FilePilot tools."""

INVALID_INPUT: str = "INVALID_INPUT"
NOT_FOUND: str = "NOT_FOUND"
PERMISSION_DENIED: str = "PERMISSION_DENIED"
TIMEOUT: str = "TIMEOUT"
APPROVAL_REQUIRED: str = "APPROVAL_REQUIRED"
INTERNAL_ERROR: str = "INTERNAL_ERROR"


ERROR_HINTS: dict[str, str] = {
    INVALID_INPUT: (
        "Check the arguments: relative_path must stay inside the workspace, "
        "query cannot be empty, page must be 1 or more and page_size "
        "must be between 1 and 100."
    ),
    NOT_FOUND: (
        "Check that the path exists inside the workspace. "
        "Call scan_files with relative_path='.' to see what is available."
    ),
    PERMISSION_DENIED: (
        "The server cannot access this file or folder. "
        "Close any program using it or choose a different folder."
    ),
    TIMEOUT: (
        "The operation took too long. Try a smaller subfolder, "
        "or increase FILEPILOT_TIMEOUT_SECONDS."
    ),
    APPROVAL_REQUIRED: (
        "Call preview_file_organization first, show the plan to the user, "
        "and call organize_directory with approved=True only after they agree."
    ),
    INTERNAL_ERROR: (
        "An unexpected error occurred. Try again, and check "
        "logs/filepilot.log if the problem continues."
    ),
}


def classify_error_message(message: str) -> str:
    """Chooses an error code for an error message returned by a service."""

    normalized_message = str(message).lower()

    if "requires explicit approval" in normalized_message:
        return APPROVAL_REQUIRED

    if "does not exist" in normalized_message or "not found" in normalized_message:
        return NOT_FOUND

    if (
        "cannot be empty" in normalized_message
        or "not a directory" in normalized_message
        or "must be" in normalized_message
        or "not permitted" in normalized_message
    ):
        return INVALID_INPUT

    return INTERNAL_ERROR


def get_hint(error_code: str) -> str:
    """Returns the recovery hint for an error code."""

    return ERROR_HINTS.get(error_code, ERROR_HINTS[INTERNAL_ERROR])
