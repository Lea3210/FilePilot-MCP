
from pathlib import Path
from typing import TypedDict

from utils.file_types import get_file_category
from models.file_models import OperationResult
from utils.timeouts import create_deadline, check_timeout


class ErrorResponse(TypedDict):
    error: str


class PreviewResult(TypedDict):
    directory: str
    total_files: int
    plan: dict[str, list[str]]
    page: int
    page_size: int
    total_pages: int
    has_next: bool


def _validate_directory(
    directory_path: str
) -> tuple[Path | None, str | None]:
    """Validates a directory path."""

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


def preview_organization(
    directory_path: str,
    page: int = 1,
    page_size: int = 50
) -> PreviewResult | ErrorResponse:
    """
    Creates a paginated preview of file organization.
    Does not move or modify any files.
    """

    _validate_pagination(page, page_size)

    directory, error = _validate_directory(directory_path)

    if error:
        return {"error": error}

    if directory is None:
        return {"error": "Directory could not be validated"}

    deadline = create_deadline(30)

    organization_plan: dict[str, list[Path]] = {}

    for file_path in directory.iterdir():
        check_timeout(deadline)

        if not file_path.is_file():
            continue

        category = get_file_category(file_path)

        organization_plan.setdefault(category, []).append(file_path)

    check_timeout(deadline)

    all_files: list[tuple[str, str]] = []

    for category, files in organization_plan.items():
        check_timeout(deadline)

        for file_path in sorted(files, key=lambda path: path.name.lower()):
            all_files.append((category, file_path.name))

    all_files.sort(key=lambda item: (item[0].lower(), item[1].lower()))

    check_timeout(deadline)

    total_files = len(all_files)

    start = (page - 1) * page_size
    paginated_files = all_files[start:start + page_size]

    paginated_plan: dict[str, list[str]] = {}

    for category, file_name in paginated_files:
        paginated_plan.setdefault(category, []).append(file_name)

    total_pages = (
        (total_files + page_size - 1) // page_size
        if total_files > 0 else 0
    )

    return {
        "directory": str(directory.resolve()),
        "total_files": total_files,
        "plan": paginated_plan,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "has_next": page < total_pages
    }


def organize_files(
    directory_path: str,
    approved: bool = False
) -> OperationResult:
    """
    Moves files into category folders only after explicit approval.
    Limits the number of returned file names to 100.
    """

    if not isinstance(approved, bool):
        return OperationResult(
            success=False,
            message="Approval must be a boolean value."
        )

    if not approved:
        return OperationResult(
            success=False,
            message="Organization requires explicit approval."
        )

    directory, error = _validate_directory(directory_path)

    if error:
        return OperationResult(
            success=False,
            message=error
        )

    if directory is None:
        return OperationResult(
            success=False,
            message="Directory could not be validated."
        )

    moved_files: list[str] = []

    for file_path in directory.iterdir():
        if not file_path.is_file():
            continue

        category = get_file_category(file_path)
        target_directory = directory / category

        try:
            target_directory.mkdir(exist_ok=True)

            target_path = target_directory / file_path.name

            if target_path.exists():
                continue

            file_path.rename(target_path)
            moved_files.append(file_path.name)

        except OSError:
            continue

    total_moved = len(moved_files)
    returned_files = moved_files[:100]

    return OperationResult(
        success=True,
        message=f"Successfully organized {total_moved} files.",
        affected_files=returned_files,
        total_affected_files=total_moved,
        affected_files_truncated=total_moved > 100
    )
