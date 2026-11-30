from pathlib import Path

from fastapi import HTTPException, status
from backend.config import settings


def get_authorized_document_path(user_id: str, filename: str) -> Path:
    """Resolve a stored document while preventing path traversal."""
    storage_root = settings.PDFS_DIR.resolve()
    file_path = (storage_root / filename).resolve()

    try:
        file_path.relative_to(storage_root)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Invalid document path.",
        ) from exc

    if not file_path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requested document was not found.",
        )

    return file_path
