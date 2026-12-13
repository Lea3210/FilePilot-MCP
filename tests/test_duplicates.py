
from services.duplicate_service import find_duplicates


def test_find_duplicates(tmp_path):
    file1 = tmp_path / "first.txt"
    file2 = tmp_path / "second.txt"
    file3 = tmp_path / "different.txt"

    file1.write_text("same content")
    file2.write_text("same content")
    file3.write_text("different content")

    result = find_duplicates(str(tmp_path))

    assert result["total_duplicate_groups"] == 1
    assert len(result["duplicates"]) == 1
    assert len(result["duplicates"][0]) == 2


def test_no_duplicates(tmp_path):
    file1 = tmp_path / "first.txt"
    file2 = tmp_path / "second.txt"

    file1.write_text("content one")
    file2.write_text("content two")

    result = find_duplicates(str(tmp_path))

    assert result["total_duplicate_groups"] == 0
