
from pathlib import Path
from typing import TypedDict

from models.file_models import FileInfo, DirectoryScanResult
from utils.file_types import get_file_category
from utils.paths import get_safe_directory
from utils.timeouts import create_deadline, check_timeout


class PaginationInfo(TypedDict):
    page: int
    page_size: int
    total_pages: int
    has_next: bool


class ErrorResponse(TypedDict):
    error: str


class SearchFilesResult(TypedDict):
    directory: str
    query: str
    total_matches: int
    files: list[str]
    page: int
    page_size: int
    total_pages: int
    has_next: bool


class StorageReport(TypedDict):
    directory: str
    total_files: int
    total_size_bytes: int
    total_size_mb: float


def _validate_directory(
    directory_path: str
) -> tuple[Path | None, str | None]:
    """Validates a directory path and returns the directory or an error."""

    if not isinstance(directory_path, str) or not directory_path.strip():
        return None, "Directory path cannot be empty"

    directory = Path(directory_path).expanduser()

    if not directory.exists():
        return None, "Directory does not exist"

    if not directory.is_dir():
        return None, "Path is not a directory"

    return directory, None


def _validate_pagination(page: int, page_size: int) -> None:
    """Validates pagination parameters."""

    if not isinstance(page, int) or isinstance(page, bool) or page < 1:
        raise ValueError("Page must be a positive integer")

    if (
        not isinstance(page_size, int)
        or isinstance(page_size, bool)
        or not 1 <= page_size <= 100
    ):
        raise ValueError("Page size must be between 1 and 100")


def _pagination_info(
    total_items: int,
    page: int,
    page_size: int
) -> PaginationInfo:
    """Creates pagination metadata."""

    total_pages = (
        (total_items + page_size - 1) // page_size
        if total_items > 0 else 0
    )

    return {
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "has_next": page < total_pages
    }


def scan_directory(
    root: str,
    relative_path: str = ".",
    page: int = 1,
    page_size: int = 50
) -> DirectoryScanResult:
    """
    Scans a directory and returns one page of file information.
    """

    _validate_pagination(page, page_size)

    if not isinstance(root, str) or not root.strip():
        raise ValueError("Root directory path cannot be empty")

    deadline = create_deadline(30)
    directory = get_safe_directory(root, relative_path)

    files: list[FileInfo] = []
    items: list[Path] = []

    for item in directory.iterdir():
        check_timeout(deadline)
        items.append(item)

    check_timeout(deadline)
    items.sort(key=lambda path: path.name.lower())
    check_timeout(deadline)

    for item in items:
        check_timeout(deadline)

        if item.is_file():
            try:
                file_info = FileInfo(
                    name=item.name,
                    extension=item.suffix.lower(),
                    size=item.stat().st_size,
                    category=get_file_category(item)
                )

                files.append(file_info)

            except OSError:
                continue

    total_files = len(files)
    start = (page - 1) * page_size
    paginated_files = files[start:start + page_size]

    return DirectoryScanResult(
        directory=str(directory),
        total_files=total_files,
        files=paginated_files,
        **_pagination_info(total_files, page, page_size)
    )


def search_files(
    directory_path: str,
    query: str,
    page: int = 1,
    page_size: int = 50
) -> SearchFilesResult | ErrorResponse:
    """
    Searches for files and returns one page of matching results.
    """

    _validate_pagination(page, page_size)

    directory, error = _validate_directory(directory_path)

    if error:
        return {"error": error}

    if directory is None:
        return {"error": "Directory could not be validated"}

    if not isinstance(query, str) or not query.strip():
        return {"error": "Search query cannot be empty"}

    deadline = create_deadline(30)
    matches: list[str] = []

    for file_path in directory.rglob("*"):
        check_timeout(deadline)

        if not file_path.is_file():
            continue

        try:
            if query.lower() in file_path.name.lower():
                matches.append(str(file_path))

        except OSError:
            continue

    check_timeout(deadline)
    matches.sort(key=lambda path: path.lower())

    total_matches = len(matches)
    start = (page - 1) * page_size
    paginated_matches = matches[start:start + page_size]

    return {
        "directory": str(directory.resolve()),
        "query": query,
        "total_matches": total_matches,
        "files": paginated_matches,
        **_pagination_info(total_matches, page, page_size)
    }


def get_storage_report(
    directory_path: str
) -> StorageReport | ErrorResponse:
    """
    Calculates total storage used by files in a directory.
    """

    directory, error = _validate_directory(directory_path)

    if error:
        return {"error": error}

    if directory is None:
        return {"error": "Directory could not be validated"}

    deadline = create_deadline(30)

    total_size = 0
    total_files = 0

    for file_path in directory.rglob("*"):
        check_timeout(deadline)

        if file_path.is_file():
            try:
                total_size += file_path.stat().st_size
                total_files += 1

            except OSError:
                continue

    return {
        "directory": str(directory.resolve()),
        "total_files": total_files,
        "total_size_bytes": total_size,
        "total_size_mb": round(total_size / (1024 * 1024), 2)
    }
