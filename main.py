
from pathlib import Path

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


# Create the MCP server
mcp = FastMCP("FilePilot")

# Define the allowed workspace
ROOT_DIRECTORY = Path.home() / "FilePilotWorkspace"
ROOT_DIRECTORY.mkdir(exist_ok=True)


@mcp.tool()
def scan_files(relative_path: str = ".") -> dict:
    """Scan files in an allowed directory and return their details."""

    directory = get_safe_directory(ROOT_DIRECTORY, relative_path)

    result = scan_directory(
        str(ROOT_DIRECTORY),
        relative_path
    )

    return result.model_dump()

@mcp.tool()
def search_files_tool(query: str, relative_path: str = ".") -> dict:
    """Search for files by name in the allowed directory."""

    directory = get_safe_directory(ROOT_DIRECTORY, relative_path)

    return search_files(str(directory), query)


@mcp.tool()
def storage_report_tool(relative_path: str = ".") -> dict:
    """Calculate storage usage in the allowed directory."""

    directory = get_safe_directory(ROOT_DIRECTORY, relative_path)

    return get_storage_report(str(directory))
@mcp.tool()
def find_duplicate_files(relative_path: str = ".") -> dict:
    """Find duplicate files in an allowed directory."""

    directory = get_safe_directory(ROOT_DIRECTORY, relative_path)

    return find_duplicates(str(directory))


@mcp.tool()
def preview_file_organization(relative_path: str = ".") -> dict:
    """Preview how files would be organized without moving anything."""

    directory = get_safe_directory(ROOT_DIRECTORY, relative_path)

    return preview_organization(str(directory))


@mcp.tool()
def organize_directory(
    relative_path: str = ".",
    approved: bool = False
) -> dict:
    """
    Organize files into category folders.
    Explicit approval is required before files are moved.
    """

    directory = get_safe_directory(ROOT_DIRECTORY, relative_path)

    result = organize_files(
        str(directory),
        approved=approved
    )

    return result.model_dump()


if __name__ == "__main__":
    mcp.run()