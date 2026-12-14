
from pathlib import Path


FILE_CATEGORIES: dict[str, set[str]] = {
    "Images": {
        ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg"
    },
    "Documents": {
        ".doc", ".docx", ".txt", ".rtf", ".odt"
    },
    "PDFs": {
        ".pdf"
    },
    "Spreadsheets": {
        ".xls", ".xlsx", ".csv"
    },
    "Presentations": {
        ".ppt", ".pptx"
    },
    "Archives": {
        ".zip", ".rar", ".7z", ".tar", ".gz"
    },
    "Audio": {
        ".mp3", ".wav", ".aac", ".flac"
    },
    "Videos": {
        ".mp4", ".avi", ".mov", ".mkv"
    }
}


def get_file_category(file_path: str | Path) -> str:
    """
    Returns the category of a file based on its extension.
    """

    extension: str = Path(file_path).suffix.lower()

    for category, extensions in FILE_CATEGORIES.items():
        if extension in extensions:
            return category

    return "Other"
