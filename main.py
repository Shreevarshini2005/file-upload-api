
import os
import uuid
import logging

from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel

from database import (
    init_db,
    save_file_record,
    STORAGE_BACKEND,
    upload_file_to_storage,
    delete_file_from_storage,
)

# Logging configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "5"))
MAX_FILE_SIZE = MAX_FILE_SIZE_MB * 1024 * 1024

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "uploads"))

ALLOWED_TYPES = {
    ".pdf": ("application/pdf", b"%PDF-"),
    ".png": ("image/png", b"\x89PNG\r\n\x1a\n"),
    ".jpg": ("image/jpeg", b"\xff\xd8\xff"),
    ".jpeg": ("image/jpeg", b"\xff\xd8\xff"),
}


# Response schemas
class UploadData(BaseModel):
    original_filename: str
    stored_filename: str
    file_size: int
    content_type: str


class UploadResponse(BaseModel):
    success: bool
    message: str
    data: UploadData


# Initialize application
app = FastAPI(
    title="File Upload API",
    description="A file upload service with validation and storage.",
    version="1.0.0"
)

if STORAGE_BACKEND == "local":
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

init_db()


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to File Upload API",
        "status": "running"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy"}


# File upload endpoint
@app.post(
    "/upload",
    response_model=UploadResponse,
    responses={
        400: {
            "description": "Invalid file type, MIME type, signature or empty file."
        },
        413: {
            "description": "Uploaded file exceeds the maximum allowed size."
        },
        500: {
            "description": "Internal server error while saving the file."
        }
    }
)
async def upload_file(file: UploadFile = File(...)):

    file_path = None
    remote_uploaded = False
    stored_filename = None

    try:
        original_filename = file.filename or ""

        # 1. Validate file extension
        extension = Path(original_filename).suffix.lower()

        if extension not in ALLOWED_TYPES:
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Only PDF, PNG and JPG are allowed."
            )

        expected_content_type, signature = ALLOWED_TYPES[extension]

        # 2. Validate MIME type
        if file.content_type != expected_content_type:
            raise HTTPException(
                status_code=400,
                detail="File content type does not match the extension."
            )

        # 3. Read file with size restriction
        content = await file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File exceeds the {MAX_FILE_SIZE_MB} MB limit."
            )

        # 4. Reject empty files
        if not content:
            raise HTTPException(
                status_code=400,
                detail="Empty files are not allowed."
            )

        # 5. Verify file signature
        if not content.startswith(signature):
            raise HTTPException(
                status_code=400,
                detail="Invalid file content."
            )

        # 6. Generate unique filename
        stored_filename = f"{uuid.uuid4().hex}{extension}"

        # 7. Save file according to storage backend
        if STORAGE_BACKEND == "supabase":

            upload_file_to_storage(
                stored_filename,
                content,
                expected_content_type
            )

            remote_uploaded = True

        else:
            file_path = UPLOAD_DIR / stored_filename
            file_path.write_bytes(content)

        # 8. Save file metadata
        save_file_record(
            original_filename,
            stored_filename,
            len(content),
            expected_content_type,
            storage_path=stored_filename
        )

        # 9. Return structured success response
        return UploadResponse(
            success=True,
            message="File uploaded successfully",
            data=UploadData(
                original_filename=original_filename,
                stored_filename=stored_filename,
                file_size=len(content),
                content_type=expected_content_type
            )
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception("Unexpected error during file upload")

        # Cleanup if metadata saving or storage fails
        if remote_uploaded and stored_filename:
            try:
                delete_file_from_storage(stored_filename)
            except Exception:
                logger.exception("Failed to clean up Supabase file")

        if file_path is not None:
            try:
                file_path.unlink(missing_ok=True)
            except OSError:
                logger.exception("Failed to clean up local file")

        raise HTTPException(
            status_code=500,
            detail="File could not be saved."
        )

    finally:
        await file.close()
