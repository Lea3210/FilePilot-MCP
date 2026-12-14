
import pytest

from services.organizer_service import (
    preview_organization,
    organize_files
)


def test_preview_organization(tmp_path):
    file1 = tmp_path / "photo.jpg"
    file2 = tmp_path / "report.pdf"

    file1.write_text("image")
    file2.write_text("document")

    result = preview_organization(str(tmp_path))

    assert result["total_files"] == 2
    assert "Images" in result["plan"]
    assert "PDFs" in result["plan"]


def test_organization_requires_approval(tmp_path):
    file1 = tmp_path / "photo.jpg"
    file1.write_text("image")

    result = organize_files(str(tmp_path), approved=False)

    assert result.success is False
    assert file1.exists()


def test_preview_organization_pagination(tmp_path):
    for index in range(3):
        (tmp_path / f"photo_{index}.jpg").write_text("image")

    result = preview_organization(
        str(tmp_path),
        page=1,
        page_size=2
    )

    assert result["total_files"] == 3
    assert result["page"] == 1
    assert result["page_size"] == 2
    assert result["total_pages"] == 2
    assert result["has_next"] is True


def test_preview_organization_second_page(tmp_path):
    for index in range(3):
        (tmp_path / f"photo_{index}.jpg").write_text("image")

    result = preview_organization(
        str(tmp_path),
        page=2,
        page_size=2
    )

    assert result["total_files"] == 3
    assert sum(len(files) for files in result["plan"].values()) == 1
    assert result["has_next"] is False


def test_preview_invalid_page(tmp_path):
    with pytest.raises(ValueError):
        preview_organization(str(tmp_path), page=0)


def test_preview_invalid_page_size(tmp_path):
    with pytest.raises(ValueError):
        preview_organization(str(tmp_path), page_size=101)


def test_preview_does_not_move_files(tmp_path):
    file1 = tmp_path / "photo.jpg"
    file1.write_text("image")

    preview_organization(str(tmp_path))

    assert file1.exists()
    assert not (tmp_path / "Images").exists()


def test_preview_timeout(tmp_path, monkeypatch):
    def raise_timeout(deadline):
        raise TimeoutError("Test timeout")

    monkeypatch.setattr(
        "services.organizer_service.check_timeout",
        raise_timeout
    )

    with pytest.raises(TimeoutError):
        preview_organization(str(tmp_path))


def test_organization_rejects_invalid_approval(tmp_path):
    file1 = tmp_path / "photo.jpg"
    file1.write_text("image")

    result = organize_files(str(tmp_path), approved="yes")

    assert result.success is False
    assert file1.exists()
