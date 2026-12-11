
# File Upload API

A backend file upload service built using FastAPI and SQLite.

## Features

- Upload PDF, PNG and JPG files
- File extension validation
- MIME type validation
- File signature verification
- Maximum file size restriction
- Empty file rejection
- Unique filename generation
- SQLite database integration
- Automated testing using Pytest

## Tech Stack

- Python
- FastAPI
- SQLite
- Pytest
- Uvicorn

## Installation

Clone the repository:

    git clone <your-repository-url>

    cd file-upload-api

Create virtual environment:

    python3 -m venv venv

Activate environment:

    source venv/bin/activate

Install dependencies:

    pip install -r requirements.txt

## Run Application

    uvicorn main:app --reload

Open Swagger documentation:

    http://127.0.0.1:8000/docs

## Run Tests

    python -m pytest -v

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Welcome message |
| GET | /health | Health check |
| POST | /upload | Upload a file |

## Database

SQLite stores uploaded file metadata, including:

- Original filename
- Stored filename
- File size
- Content type
- Upload timestamp

## Author

Shree Varshini
