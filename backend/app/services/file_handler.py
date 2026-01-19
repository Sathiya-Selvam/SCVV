"""
File Handling Service
Handles file uploads, validation, and storage.

Why this module exists:
- Academic: Shows file handling and validation
- Industry: Centralizes file operations (security, validation)
"""

import shutil
from pathlib import Path
from typing import Dict, Any
from fastapi import UploadFile
import logging

from app.core.settings import settings

logger = logging.getLogger(__name__)


def validate_file(file: UploadFile) -> Dict[str, Any]:
    """
    Validate uploaded file.
    
    Checks:
    1. File extension is allowed
    2. File size is within limit
    3. File type is valid
    
    Args:
        file: Uploaded file
    
    Returns:
        Dictionary with validation result
    """
    # Check file extension
    file_extension = Path(file.filename).suffix[1:].lower() if file.filename else ""
    
    if file_extension not in settings.allowed_extensions.split(","):
        return {
            "valid": False,
            "reason": f"File type '{file_extension}' not allowed. Allowed types: {settings.allowed_extensions}"
        }
    
    # Check file size (read first chunk to estimate)
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning
    
    if file_size > settings.max_file_size:
        return {
            "valid": False,
            "reason": f"File size {file_size} exceeds maximum {settings.max_file_size} bytes"
        }
    
    if file_size == 0:
        return {
            "valid": False,
            "reason": "File is empty"
        }
    
    return {
        "valid": True,
        "file_size": file_size,
        "file_extension": file_extension
    }


async def save_uploaded_file(file: UploadFile, certificate_id: str) -> str:
    """
    Save uploaded file to disk.
    
    Args:
        file: Uploaded file
        certificate_id: Certificate ID (for filename)
    
    Returns:
        Path to saved file
    """
    # Get file extension
    file_extension = Path(file.filename).suffix if file.filename else ".png"
    
    # Create upload directory if needed
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(exist_ok=True, parents=True)
    
    # Generate filename
    filename = f"{certificate_id}{file_extension}"
    file_path = upload_dir / filename
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    logger.info(f"Saved uploaded file: {file_path}")
    
    return str(file_path)
