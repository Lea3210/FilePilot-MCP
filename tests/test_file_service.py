
import pytest

from services.file_service import scan_directory


def test_scan_directory(tmp_path):
    file1 = tmp_path / "document.pdf"
    file2 = tmp_path / "photo.jpg"

    file1.write_text("PDF content")
    file2.write_text("Image content")

    result = scan_directory(str(tmp_path))

    assert result.total_files == 2
    assert len(result.files) == 2

    names = {file.name for file in result.files}

    assert "document.pdf" in names
    assert "photo.jpg" in names


def test_scan_empty_directory(tmp_path):
    result = scan_directory(str(tmp_path))

    assert result.total_files == 0
    assert result.files == []


def test_scan_directory_pagination(tmp_path):
    for name in ["a.txt", "b.txt", "c.txt"]:
        (tmp_path / name).write_text("content")

    result = scan_directory(
        str(tmp_path),
        page=1,
        page_size=2
    )

    assert result.total_files == 3
    assert len(result.files) == 2
    assert result.page == 1
    assert result.page_size == 2
    assert result.total_pages == 2
    assert result.has_next is True


def test_scan_directory_second_page(tmp_path):
    for name in ["a.txt", "b.txt", "c.txt"]:
        (tmp_path / name).write_text("content")

    result = scan_directory(
        str(tmp_path),
        page=2,
        page_size=2
    )

    assert len(result.files) == 1
    assert result.files[0].name == "c.txt"
    assert result.has_next is False


def test_scan_directory_invalid_page(tmp_path):
    with pytest.raises(ValueError):
        scan_directory(str(tmp_path), page=0)


def test_scan_directory_invalid_page_size(tmp_path):
    with pytest.raises(ValueError):
        scan_directory(str(tmp_path), page_size=101)


def test_scan_directory_timeout(tmp_path, monkeypatch):
    def raise_timeout(deadline):
        raise TimeoutError("Test timeout")

    monkeypatch.setattr(
        "services.file_service.check_timeout",
        raise_timeout
    )

    with pytest.raises(TimeoutError):
        scan_directory(str(tmp_path))
