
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


def test_find_duplicates_pagination(tmp_path):
    for index in range(3):
        (tmp_path / f"first_{index}.txt").write_text(
            f"duplicate content {index}"
        )
        (tmp_path / f"second_{index}.txt").write_text(
            f"duplicate content {index}"
        )

    result = find_duplicates(
        str(tmp_path),
        page=1,
        page_size=2
    )

    assert result["total_duplicate_groups"] == 3
    assert len(result["duplicates"]) == 2
    assert result["page"] == 1
    assert result["page_size"] == 2
    assert result["total_pages"] == 2
    assert result["has_next"] is True


def test_find_duplicates_second_page(tmp_path):
    for index in range(3):
        (tmp_path / f"first_{index}.txt").write_text(
            f"duplicate content {index}"
        )
        (tmp_path / f"second_{index}.txt").write_text(
            f"duplicate content {index}"
        )

    result = find_duplicates(
        str(tmp_path),
        page=2,
        page_size=2
    )

    assert len(result["duplicates"]) == 1
    assert result["page"] == 2
    assert result["has_next"] is False


def test_find_duplicates_invalid_page(tmp_path):
    result = find_duplicates(str(tmp_path), page=0)

    assert "error" in result


def test_find_duplicates_invalid_page_size(tmp_path):
    result = find_duplicates(str(tmp_path), page_size=101)

    assert "error" in result


def test_find_duplicates_empty_path():
    result = find_duplicates("")

    assert "error" in result


def test_find_duplicates_timeout(tmp_path, monkeypatch):
    def raise_timeout(deadline):
        raise TimeoutError("Test timeout")

    monkeypatch.setattr(
        "services.duplicate_service.check_timeout",
        raise_timeout
    )

    import pytest

    with pytest.raises(TimeoutError):
        find_duplicates(str(tmp_path))
