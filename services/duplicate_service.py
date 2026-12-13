
from pathlib import Path
from collections import defaultdict

from utils.hashing import calculate_file_hash


def find_duplicates(directory_path: str) -> dict:
    """
    Finds duplicate files by comparing their SHA-256 hashes.
    """

    directory = Path(directory_path)

    if not directory.exists() or not directory.is_dir():
        return {"error": "Directory does not exist"}

    files_by_size = defaultdict(list)

    for file_path in directory.iterdir():
        if file_path.is_file():
            try:
                files_by_size[file_path.stat().st_size].append(file_path)
            except OSError:
                continue

    duplicates = []

    for same_size_files in files_by_size.values():
        if len(same_size_files) < 2:
            continue

        files_by_hash = defaultdict(list)

        for file_path in same_size_files:
            try:
                file_hash = calculate_file_hash(file_path)
                files_by_hash[file_hash].append(str(file_path))
            except OSError:
                continue

        for same_hash_files in files_by_hash.values():
            if len(same_hash_files) > 1:
                duplicates.append(same_hash_files)

    return {
        "directory": str(directory.resolve()),
        "total_duplicate_groups": len(duplicates),
        "duplicates": duplicates
    }
