IMPLEMENTATION NOTES
File Upload API — BE-032
Author: Shree Varshini Project: Backend Development – File Upload API Version: 1.0.0
1. Project Overview
This project implements a standalone File Upload API using Python and FastAPI. It allows users to upload PDF, PNG and JPG files while enforcing file type and size restrictions.
Uploaded files are stored locally, and their metadata is persisted in an SQLite database.
2. Technology Stack
Python
FastAPI
SQLite
Pydantic
Pytest
Uvicorn
3. API Endpoints
Method
Endpoint
Purpose
GET
/
Welcome message
GET
/health
Health check
POST
/upload
Upload a file
4. File Validation
The API implements the following validation rules:
Only PDF, PNG, JPG and JPEG extensions are accepted.
MIME type must match the file extension.
File signatures are checked to verify the actual file content.
Maximum permitted file size is 5 MB by default.
Empty files are rejected.
Oversized files are rejected with HTTP 413.
Invalid files are rejected with HTTP 400.
The maximum file size can be configured using the MAX_FILE_SIZE_MB environment variable.
5. File Storage
Valid uploaded files are stored in the local uploads/ directory.
A UUID-based filename is generated for every upload. This prevents files with identical original filenames from overwriting each other.
The original filename is retained in the database.
The upload directory can be configured using the UPLOAD_DIR environment variable.
6. Database Persistence
SQLite is used to persist uploaded file metadata.
The uploaded_files table contains:
ID
Original filename
Stored filename
File size
Content type
Upload timestamp
The database location can be configured using the DATABASE_PATH environment variable.
Parameterized SQL queries are used when inserting records.
7. Request and Response Handling
The upload endpoint accepts a file through a multipart/form-data request.
Pydantic response models define the successful response structure.
The successful response contains:
Success status
Response message
Original filename
Stored filename
File size
Content type
8. Error Handling
The API documents the following HTTP status codes:
Status
Description
200
File uploaded successfully
400
Invalid file or empty file
413
File exceeds maximum size
422
Request validation error
500
File storage failure
Partially saved files are removed if an exception occurs during the upload process.
9. Automated Testing
Automated tests are implemented using Pytest.
The following seven test cases were executed successfully:
Valid PNG upload
Invalid file type
Oversized file
Duplicate filename
Empty file upload
Invalid file signature
Valid PDF upload
Latest test result: 7 passed.
10. Security and Configuration
File extensions, MIME types and file signatures are validated.
File size is restricted.
UUID filenames reduce filename collision risks.
Environment variables are used for application configuration.
.env files are excluded through .gitignore.
Uploaded files, test data and local database files are excluded from Git tracking.
11. Conclusion
The project demonstrates a standalone backend file upload service with file validation, controlled HTTP errors, local storage, SQLite persistence and automated testing.
It fulfils the core file type and file size enforcement requirements of the BE-032 assignment.
