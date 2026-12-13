
from pathlib import Path

from utils.file_types import get_file_category
from models.file_models import OperationResult


def preview_organization(directory_path: str) -> dict:
    """
    Creates a preview of how files should be organized.
    Does not move or modify any files.
    """

    directory = Path(directory_path)

    if not directory.exists() or not directory.is_dir():
        return {"error": "Directory does not exist"}

    organization_plan = {}

    for file_path in directory.iterdir():
        if not file_path.is_file():
            continue

        category = get_file_category(file_path)

        organization_plan.setdefault(category, []).append(file_path.name)

    return {
        "directory": str(directory.resolve()),
        "total_files": sum(len(files) for files in organization_plan.values()),
        "plan": organization_plan
    }


def organize_files(directory_path: str, approved: bool = False) -> OperationResult:
    """
    Moves files into category folders only after explicit approval.
    """

    if not approved:
        return OperationResult(
            success=False,
            message="Organization requires explicit approval."
        )

    directory = Path(directory_path)

    if not directory.exists() or not directory.is_dir():
        return OperationResult(
            success=False,
            message="Directory does not exist."
        )

    moved_files = []

    for file_path in directory.iterdir():
        if not file_path.is_file():
            continue

        category = get_file_category(file_path)
        target_directory = directory / category
        target_directory.mkdir(exist_ok=True)

        target_path = target_directory / file_path.name

        if target_path.exists():
            continue

        try:
            file_path.rename(target_path)
            moved_files.append(file_path.name)
        except OSError:
            continue

    return OperationResult(
        success=True,
        message=f"Successfully organized {len(moved_files)} files.",
        affected_files=moved_files
    )
