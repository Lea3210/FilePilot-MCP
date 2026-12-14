
from pathlib import Path
from typing import Any, Callable

from fastmcp import FastMCP

from services.file_service import (
    scan_directory,
    search_files,
    get_storage_report
)
from services.duplicate_service import find_duplicates
from services.organizer_service import (
    preview_organization,
    organize_files
)
from utils.error_codes import (
    INVALID_INPUT,
    NOT_FOUND,
    PERMISSION_DENIED,
    TIMEOUT,
    INTERNAL_ERROR,
    classify_error_message
)
from utils.paths import get_safe_directory
from utils.responses import success_response, error_response
from utils.logger import logger


# Create the MCP server
mcp = FastMCP("FilePilot")

# Define the allowed workspace
ROOT_DIRECTORY = Path.home() / "FilePilotWorkspace"
ROOT_DIRECTORY.mkdir(exist_ok=True)


def run_safely(
    action: Callable[[], Any],
    success_message: str,
    action_name: str
) -> dict[str, Any]:
    """Run an action, log its result, and return a standardized response."""

    logger.info("Action started: %s", action_name)

    try:
        result = action()

        if hasattr(result, "model_dump"):
            result = result.model_dump()

        if isinstance(result, dict):
            if result.get("error"):
                error_message = str(result["error"])

                logger.warning(
                    "Action failed: %s | Error: %s",
                    action_name,
                    error_message
                )

                return error_response(
                    error_message,
                    error_code=classify_error_message(error_message)
                )

            if "success" in result:
                is_successful = result["success"]
                message = result.get("message", success_message)

                data = {
                    key: value
                    for key, value in result.items()
                    if key not in ("success", "message")
                }

                if is_successful:
                    logger.info(
                        "Action completed successfully: %s",
                        action_name
                    )
                    return success_response(message, data)

                logger.warning(
                    "Action completed unsuccessfully: %s | %s",
                    action_name,
                    message
                )

                return error_response(
                    message,
                    data,
                    error_code=classify_error_message(message)
                )

        logger.info("Action completed successfully: %s", action_name)
        return success_response(success_message, result)

    except PermissionError:
        logger.exception("Permission denied during action: %s", action_name)
        return error_response(
            "Permission denied.",
            error_code=PERMISSION_DENIED
        )

    except FileNotFoundError:
        logger.exception(
            "File or directory not found during action: %s",
            action_name
        )
        return error_response(
            "The requested file or directory was not found.",
            error_code=NOT_FOUND
        )

    except NotADirectoryError:
        logger.exception("Invalid directory during action: %s", action_name)
        return error_response(
            "The specified path is not a directory.",
            error_code=INVALID_INPUT
        )

    except ValueError as error:
        logger.exception("Invalid input during action: %s", action_name)
        return error_response(
            str(error),
            error_code=INVALID_INPUT
        )

    except TimeoutError:
        logger.exception("Timeout during action: %s", action_name)
        return error_response(
            "The operation timed out.",
            error_code=TIMEOUT
        )

    except OSError:
        logger.exception("File system error during action: %s", action_name)
        return error_response(
            "A file system error occurred.",
            error_code=INTERNAL_ERROR
        )

    except Exception:
        logger.exception("Unexpected error during action: %s", action_name)
        return error_response(
            "An unexpected internal error occurred.",
            error_code=INTERNAL_ERROR
        )


@mcp.tool()
def scan_files(
    relative_path: str = ".",
    page: int = 1,
    page_size: int = 50
) -> dict:
    """
    List the files in a folder of the FilePilot workspace.

    Use this first to see what is in the workspace, or to get the name,
    extension, size and category of each file in one folder.
    Subfolders are not included.

    Args:
        relative_path: Folder inside the workspace ("." is the workspace root).
        page: Page number, starting at 1.
        page_size: Files per page, between 1 and 100.

    Returns:
        A response with success, message and data. data holds directory,
        total_files, files (name, extension, size, category), page,
        page_size, total_pages and has_next. On failure, data holds
        error_code and hint.
    """

    return run_safely(
        lambda: scan_directory(
            str(ROOT_DIRECTORY),
            relative_path,
            page,
            page_size
        ),
        "Files scanned successfully.",
        "scan_files"
    )


@mcp.tool()
def search_files_tool(
    query: str,
    relative_path: str = ".",
    page: int = 1,
    page_size: int = 50
) -> dict:
    """
    Search for files whose name contains a text, including in subfolders.

    Use this when the user is looking for a specific file or for files
    with a word in their name. The search is not case-sensitive.

    Args:
        query: Text to look for in file names. Cannot be empty.
        relative_path: Folder inside the workspace to search in.
        page: Page number, starting at 1.
        page_size: Results per page, between 1 and 100.

    Returns:
        A response with success, message and data. data holds the matching
        files with pagination details (page, total_pages, has_next).
        On failure, data holds error_code and hint.
    """

    def action():
        directory = get_safe_directory(ROOT_DIRECTORY, relative_path)

        return search_files(
            str(directory),
            query,
            page,
            page_size
        )

    return run_safely(
        action,
        "File search completed successfully.",
        "search_files_tool"
    )


@mcp.tool()
def storage_report_tool(relative_path: str = ".") -> dict:
    """
    Report how many files a folder holds and how much space they use.

    Use this when the user asks about storage, folder size or disk usage.
    Files in subfolders are counted too.

    Args:
        relative_path: Folder inside the workspace ("." is the workspace root).

    Returns:
        A response with success, message and data. data holds directory,
        total_files, total_size_bytes and total_size_mb.
        On failure, data holds error_code and hint.
    """

    def action():
        directory = get_safe_directory(ROOT_DIRECTORY, relative_path)
        return get_storage_report(str(directory))

    return run_safely(
        action,
        "Storage report generated successfully.",
        "storage_report_tool"
    )


@mcp.tool()
def find_duplicate_files(
    relative_path: str = ".",
    page: int = 1,
    page_size: int = 50
) -> dict:
    """
    Find files with identical content, compared by SHA-256 hash.

    Use this when the user wants to find duplicates or free up space.
    Files are compared by content, so duplicates with different names
    are found too. Only the files directly in the folder are compared
    (subfolders are not included). Nothing is deleted.

    Args:
        relative_path: Folder inside the workspace to check.
        page: Page number, starting at 1.
        page_size: Duplicate groups per page, between 1 and 100.

    Returns:
        A response with success, message and data. data holds
        total_duplicate_groups, duplicates (groups of file paths that
        share a hash) and pagination details.
        On failure, data holds error_code and hint.
    """

    def action():
        directory = get_safe_directory(ROOT_DIRECTORY, relative_path)

        return find_duplicates(
            str(directory),
            page,
            page_size
        )

    return run_safely(
        action,
        "Duplicate scan completed successfully.",
        "find_duplicate_files"
    )


@mcp.tool()
def preview_file_organization(
    relative_path: str = ".",
    page: int = 1,
    page_size: int = 50
) -> dict:
    """
    Show how the files in a folder would be sorted into category folders.

    Use this before organize_directory, and show the plan to the user
    so they can approve it. Nothing is moved.

    Args:
        relative_path: Folder inside the workspace to preview.
        page: Page number, starting at 1.
        page_size: Files per page, between 1 and 100.

    Returns:
        A response with success, message and data. data holds total_files,
        plan (category name mapped to file names) and pagination details.
        On failure, data holds error_code and hint.
    """

    def action():
        directory = get_safe_directory(ROOT_DIRECTORY, relative_path)

        return preview_organization(
            str(directory),
            page,
            page_size
        )

    return run_safely(
        action,
        "Organization preview generated successfully.",
        "preview_file_organization"
    )


@mcp.tool()
def organize_directory(
    relative_path: str = ".",
    approved: bool = False
) -> dict:
    """
    Move the files in a folder into category folders (Images, Documents...).

    This changes the user's files. Call preview_file_organization first,
    show the plan to the user, and set approved=True only after the user
    has agreed. Files whose name already exists in the target folder
    are skipped.

    Args:
        relative_path: Folder inside the workspace to organize.
        approved: Must be True, or nothing is moved.

    Returns:
        A response with success, message and data. data holds
        affected_files (up to 100 names), total_affected_files and
        affected_files_truncated (True when more than 100 files moved).
        Without approval, error_code is APPROVAL_REQUIRED.
    """

    def action():
        directory = get_safe_directory(ROOT_DIRECTORY, relative_path)
        return organize_files(str(directory), approved=approved)

    return run_safely(
        action,
        "File organization completed successfully.",
        "organize_directory"
    )


if __name__ == "__main__":
    logger.info("FilePilot server starting.")
    mcp.run()
