
import os
import sqlite3

from pathlib import Path
from contextlib import closing


# Database configuration
DATABASE_PATH = Path(
    os.getenv("DATABASE_PATH", "data/files.db")
)


# Database connection
def get_connection():

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    return sqlite3.connect(DATABASE_PATH, timeout=10)


# Initialize database
def init_db():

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


# Save uploaded file information
def save_file_record(
    original_filename,
    stored_filename,
    file_size,
    content_type
):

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
