
from pathlib import Path

from models.file_models import FileInfo, DirectoryScanResult
from utils.file_types import get_file_category
from utils.paths import get_safe_directory


def scan_directory(root: str, relative_path: str = ".") -> DirectoryScanResult:
    """
    Scans a directory and returns information about its files.
    """

    directory = get_safe_directory(root, relative_path)

    files = []

    for item in directory.iterdir():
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

    return DirectoryScanResult(
        directory=str(directory),
        total_files=len(files),
        files=files
    )



def search_files(directory_path: str, query: str) -> dict:
    """
    Searches for files by name inside a directory and its subdirectories.
    """

    directory = Path(directory_path)

    if not directory.exists() or not directory.is_dir():
        return {"error": "Directory does not exist"}

    if not query.strip():
        return {"error": "Search query cannot be empty"}

    matches = []

    for file_path in directory.rglob("*"):
        if not file_path.is_file():
            continue

        try:
            if query.lower() in file_path.name.lower():
                matches.append(str(file_path))
        except OSError:
            continue

    return {
        "directory": str(directory.resolve()),
        "query": query,
        "total_matches": len(matches),
        "files": matches
    }
def get_storage_report(directory_path: str) -> dict:
    """
    Calculates total storage used by files in a directory.
    """

    directory = Path(directory_path)

    if not directory.exists() or not directory.is_dir():
        return {"error": "Directory does not exist"}

    total_size = 0
    total_files = 0

    for file_path in directory.rglob("*"):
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
