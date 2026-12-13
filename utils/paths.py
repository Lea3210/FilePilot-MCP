
from pathlib import Path


def get_safe_path(root: str | Path, relative_path: str) -> Path:
    """
    Creates a safe path inside the allowed root directory.
    Prevents access to files outside the root directory.
    """

    root_path = Path(root).resolve()
    target_path = (root_path / relative_path).resolve()

    if not target_path.is_relative_to(root_path):
        raise ValueError("Access outside the allowed directory is not permitted.")

    return target_path


def get_safe_directory(root: str | Path, relative_path: str = ".") -> Path:
    """
    Returns a directory path after checking that it exists.
    """

    directory = get_safe_path(root, relative_path)

    if not directory.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")

    if not directory.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    return directory


def get_safe_file(root: str | Path, relative_path: str) -> Path:
    """
    Returns a file path after checking that it exists.
    """

    file_path = get_safe_path(root, relative_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if not file_path.is_file():
        raise IsADirectoryError(f"Not a file: {file_path}")

    return file_path
