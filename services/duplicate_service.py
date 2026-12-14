
from pathlib import Path
from collections import defaultdict
from typing import TypedDict

from utils.hashing import calculate_file_hash
from utils.timeouts import create_deadline, check_timeout


class ErrorResponse(TypedDict):
    error: str


class DuplicateResult(TypedDict):
    directory: str
    total_duplicate_groups: int
    duplicates: list[list[str]]
    page: int
    page_size: int
    total_pages: int
    has_next: bool


def find_duplicates(
    directory_path: str,
    page: int = 1,
    page_size: int = 50
) -> DuplicateResult | ErrorResponse:
    """
    Finds duplicate files using SHA-256 hashes
    and returns paginated duplicate groups.
    """

    if not isinstance(directory_path, str) or not directory_path.strip():
        return {"error": "Directory path cannot be empty"}

    if not isinstance(page, int) or isinstance(page, bool) or page < 1:
        return {"error": "Page must be a positive integer"}

    if (
        not isinstance(page_size, int)
        or isinstance(page_size, bool)
        or not 1 <= page_size <= 100
    ):
        return {"error": "Page size must be between 1 and 100"}

    directory = Path(directory_path).expanduser()

    if not directory.exists():
        return {"error": "Directory does not exist"}

    if not directory.is_dir():
        return {"error": "Path is not a directory"}

    deadline = create_deadline(30)

    files_by_size: dict[int, list[Path]] = defaultdict(list)

    for file_path in directory.iterdir():
        check_timeout(deadline)

        if file_path.is_file():
            try:
                files_by_size[file_path.stat().st_size].append(file_path)
            except OSError:
                continue

    duplicates: list[list[str]] = []

    for same_size_files in files_by_size.values():
        check_timeout(deadline)

        if len(same_size_files) < 2:
            continue

        files_by_hash: dict[str, list[str]] = defaultdict(list)

        for file_path in same_size_files:
            check_timeout(deadline)

            try:
                file_hash = calculate_file_hash(file_path)
                files_by_hash[file_hash].append(str(file_path))
            except OSError:
                continue

        for same_hash_files in files_by_hash.values():
            check_timeout(deadline)

            if len(same_hash_files) > 1:
                duplicates.append(
                    sorted(same_hash_files, key=str.lower)
                )

    check_timeout(deadline)
    duplicates.sort(key=lambda group: group[0].lower())

    total_groups = len(duplicates)
    start = (page - 1) * page_size
    paginated_duplicates = duplicates[start:start + page_size]

    total_pages = (
        (total_groups + page_size - 1) // page_size
        if total_groups > 0 else 0
    )

    return {
        "directory": str(directory.resolve()),
        "total_duplicate_groups": total_groups,
        "duplicates": paginated_duplicates,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "has_next": page < total_pages
    }
