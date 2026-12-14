
from pydantic import BaseModel, Field


class FileInfo(BaseModel):
    name: str
    extension: str
    size: int = Field(ge=0)
    category: str


class DirectoryScanResult(BaseModel):
    directory: str
    total_files: int = Field(ge=0)
    files: list[FileInfo]

    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=100)
    total_pages: int = Field(default=1, ge=0)
    has_next: bool = False



class OperationResult(BaseModel):
    success: bool
    message: str
    affected_files: list[str] = Field(default_factory=list)
    total_affected_files: int = Field(default=0, ge=0)
    affected_files_truncated: bool = False
