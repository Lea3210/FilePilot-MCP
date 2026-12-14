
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
                error_message = result["error"]
                normalized_message = str(error_message).lower()

                if (
                    "does not exist" in normalized_message
                    or "not found" in normalized_message
                ):
                    error_code = "NOT_FOUND"
                elif (
                    "cannot be empty" in normalized_message
                    or "not a directory" in normalized_message
                ):
                    error_code = "INVALID_INPUT"
                else:
                    error_code = "INTERNAL_ERROR"

                logger.warning(
                    "Action failed: %s | Error: %s",
                    action_name,
                    error_message
                )

                return error_response(
                    str(error_message),
                    error_code=error_code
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
                    error_code="INTERNAL_ERROR"
                )

        logger.info("Action completed successfully: %s", action_name)
        return success_response(success_message, result)

    except PermissionError:
        logger.exception("Permission denied during action: %s", action_name)
        return error_response(
            "Permission denied.",
            error_code="PERMISSION_DENIED"
        )

    except FileNotFoundError:
        logger.exception(
            "File or directory not found during action: %s",
            action_name
        )
        return error_response(
            "The requested file or directory was not found.",
            error_code="NOT_FOUND"
        )

    except NotADirectoryError:
        logger.exception("Invalid directory during action: %s", action_name)
        return error_response(
            "The specified path is not a directory.",
            error_code="INVALID_INPUT"
        )

    except ValueError as error:
        logger.exception("Invalid input during action: %s", action_name)
        return error_response(
            str(error),
            error_code="INVALID_INPUT"
        )

    except TimeoutError:
        logger.exception("Timeout during action: %s", action_name)
        return error_response(
            "The operation timed out.",
            error_code="TIMEOUT"
        )

    except OSError:
        logger.exception("File system error during action: %s", action_name)
        return error_response(
            "A file system error occurred.",
            error_code="INTERNAL_ERROR"
        )

    except Exception:
        logger.exception("Unexpected error during action: %s", action_name)
        return error_response(
            "An unexpected internal error occurred.",
            error_code="INTERNAL_ERROR"
        )


@mcp.tool()
def scan_files(
    relative_path: str = ".",
    page: int = 1,
    page_size: int = 50
) -> dict:
    """Scan files in an allowed directory with pagination."""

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
    """Search for files by name with pagination."""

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
    """Calculate storage usage in the allowed directory."""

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
    """Find duplicate files with pagination."""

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
    """Preview file organization with pagination without moving anything."""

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
    Organize files into category folders.
    Explicit approval is required before files are moved.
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
    logger.info("FilePilot logging test successful.")
    mcp.run()
