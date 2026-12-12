
import os
import sqlite3
from pathlib import Path
from contextlib import closing
from functools import lru_cache
from supabase import create_client

# Configuration
STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", "local").lower()

DATABASE_PATH = Path(
    os.getenv("DATABASE_PATH", "data/files.db")
)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
SUPABASE_BUCKET = os.getenv("SUPABASE_BUCKET", "uploaded-files")


@lru_cache(maxsize=1)
def get_supabase_client():
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError("Supabase credentials are missing.")

    return create_client(SUPABASE_URL, SUPABASE_KEY)


def get_connection():
    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )
    return sqlite3.connect(DATABASE_PATH, timeout=10)


# Initialize local SQLite database
def init_db():
    if STORAGE_BACKEND == "supabase":
        return

    with closing(get_connection()) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS uploaded_files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_filename TEXT NOT NULL,
                stored_filename TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                content_type TEXT NOT NULL,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.commit()


# Upload file to Supabase Storage
def upload_file_to_storage(stored_filename, content, content_type):
    client = get_supabase_client()

    return client.storage.from_(SUPABASE_BUCKET).upload(
        path=stored_filename,
        file=content,
        file_options={
            "content-type": content_type,
            "upsert": "false"
        }
    )


# Delete file from Supabase Storage
def delete_file_from_storage(stored_filename):
    client = get_supabase_client()

    return client.storage.from_(SUPABASE_BUCKET).remove(
        [stored_filename]
    )


# Save uploaded file metadata
def save_file_record(
    original_filename,
    stored_filename,
    file_size,
    content_type,
    storage_path=None
):
    if STORAGE_BACKEND == "supabase":
        client = get_supabase_client()

        return client.table("uploaded_files").insert({
            "original_filename": original_filename,
            "stored_filename": stored_filename,
            "file_size": file_size,
            "content_type": content_type,
            "storage_path": storage_path or stored_filename
        }).execute()

    with closing(get_connection()) as connection:
        connection.execute("""
            INSERT INTO uploaded_files (
                original_filename,
                stored_filename,
                file_size,
                content_type
            )
            VALUES (?, ?, ?, ?)
        """, (
            original_filename,
            stored_filename,
            file_size,
            content_type
        ))
        connection.commit()
