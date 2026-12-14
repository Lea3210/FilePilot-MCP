import pytest

from utils.paths import get_safe_path, get_safe_directory, get_safe_file


def test_safe_path_inside_root(tmp_path):
    result = get_safe_path(tmp_path, "folder/file.txt")

    assert result == (tmp_path / "folder" / "file.txt").resolve()


def test_safe_path_root_itself(tmp_path):
    assert get_safe_path(tmp_path, ".") == tmp_path.resolve()


def test_safe_path_blocks_parent_traversal(tmp_path):
    with pytest.raises(ValueError):
        get_safe_path(tmp_path, "../outside.txt")


def test_safe_path_blocks_nested_traversal(tmp_path):
    with pytest.raises(ValueError):
        get_safe_path(tmp_path, "folder/../../outside")


def test_safe_path_blocks_absolute_path(tmp_path):
    outside = tmp_path.parent / "outside"

    with pytest.raises(ValueError):
        get_safe_path(tmp_path, str(outside))


def test_safe_directory_returns_existing_directory(tmp_path):
    (tmp_path / "docs").mkdir()

    assert get_safe_directory(tmp_path, "docs") == (tmp_path / "docs").resolve()


def test_safe_directory_missing(tmp_path):
    with pytest.raises(FileNotFoundError):
        get_safe_directory(tmp_path, "missing")


def test_safe_directory_rejects_file(tmp_path):
    (tmp_path / "file.txt").write_text("content")

    with pytest.raises(NotADirectoryError):
        get_safe_directory(tmp_path, "file.txt")


def test_safe_file_returns_existing_file(tmp_path):
    (tmp_path / "file.txt").write_text("content")

    assert get_safe_file(tmp_path, "file.txt") == (tmp_path / "file.txt").resolve()


def test_safe_file_missing(tmp_path):
    with pytest.raises(FileNotFoundError):
        get_safe_file(tmp_path, "missing.txt")


def test_safe_file_rejects_directory(tmp_path):
    (tmp_path / "docs").mkdir()

    with pytest.raises(IsADirectoryError):
        get_safe_file(tmp_path, "docs")
