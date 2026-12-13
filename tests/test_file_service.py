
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

