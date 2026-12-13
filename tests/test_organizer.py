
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

