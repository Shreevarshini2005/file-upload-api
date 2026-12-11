
import os
import uuid
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel

from database import init_db, save_file_record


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
    description="A file upload service with validation and SQLite storage.",
    version="1.0.0"
)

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
            "description": "Invalid file type, MIME type, file signature or empty file."
        },
        413: {
            "description": "Uploaded file exceeds the maximum allowed size of 5 MB."
        },
        500: {
            "description": "Internal server error while saving the file."
        }
    }
)

async def upload_file(file: UploadFile = File(...)):

    file_path = None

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
        file_path = UPLOAD_DIR / stored_filename

        # 7. Save file locally
        file_path.write_bytes(content)

        # 8. Save metadata in database
        save_file_record(
            original_filename,
            stored_filename,
            len(content),
            expected_content_type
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
        # Remove partially saved files if an error occurs
        if file_path is not None:
            file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="File could not be saved."
        )

    finally:
        await file.close()
