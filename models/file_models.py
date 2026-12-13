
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


class OperationResult(BaseModel):
    success: bool
    message: str
    affected_files: list[str] = Field(default_factory=list)
