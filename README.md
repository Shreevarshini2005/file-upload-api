# File Upload API

A standalone backend file upload service built using Python, FastAPI, and SQLite.

This project was developed as part of the BE-032 Backend Development Individual Assignment.

## Features

- Upload PDF, PNG, and JPG files.
- Validate file extensions and MIME types.
- Verify file signatures to identify invalid file content.
- Enforce maximum file size restrictions.
- Reject empty files.
- Generate unique filenames using UUID.
- Store uploaded files locally.
- Persist file metadata in SQLite.
- Handle invalid uploads using HTTP error responses.
- Automated testing using Pytest.

## Technology Stack

- Python 3.13
- FastAPI
- SQLite
- Pydantic
- Uvicorn
- Pytest

## Project Structure

```text
file-upload-api/
├── main.py
├── database.py
├── requirements.txt
├── README.md
├── IMPLEMENTATION_NOTES.md
├── tests/
├── test_data/
├── uploads/
├── data/
└── .gitignore
```

## Installation

Clone the repository:

```bash
git clone <your-repository-url>
cd file-upload-api
```

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Application

```bash
uvicorn main:app --reload
```

Open the interactive Swagger documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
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

Uploaded files are stored locally.

## Automated Testing

Run the test suite:

```bash
python -m pytest -v
```

### Test Results

All seven test cases passed:

1. Valid PNG upload
2. Invalid file type
3. Oversized file
4. Duplicate filename
5. Empty file upload
6. Invalid file signature
7. Valid PDF upload

**Latest result: 7 passed.**

## Security and Configuration

- File extensions, MIME types, and file signatures are validated.
- File size is restricted.
- UUID filenames reduce filename collision risks.
- Environment variables support application configuration.
- Sensitive environment files and local data are excluded through `.gitignore`.

## Author

Shree Varshini