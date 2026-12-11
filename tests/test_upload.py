
import io
import os
import struct
import zlib
import pytest

from pathlib import Path
from fastapi.testclient import TestClient


TEST_DIR = Path("test_data")
TEST_DIR.mkdir(exist_ok=True)

os.environ["DATABASE_PATH"] = str(TEST_DIR / "test_files.db")
os.environ["UPLOAD_DIR"] = str(TEST_DIR / "uploads")

from main import app


@pytest.fixture
def client():
    from database import init_db

    init_db()

    with TestClient(app) as test_client:
        yield test_client


def create_png():
    def create_chunk(chunk_type, data):
        chunk = chunk_type + data
        return (
            struct.pack(">I", len(data))
            + chunk
            + struct.pack(">I", zlib.crc32(chunk) & 0xFFFFFFFF)
        )

    png_signature = b"\x89PNG\r\n\x1a\n"

    ihdr = struct.pack(
        ">IIBBBBB",
        1, 1, 8, 2, 0, 0, 0
    )

    image_data = zlib.compress(b"\x00\xff\x00\x00")

    return (
        png_signature
        + create_chunk(b"IHDR", ihdr)
        + create_chunk(b"IDAT", image_data)
        + create_chunk(b"IEND", b"")
    )


def test_valid_png_upload(client):
    response = client.post(
        "/upload",
        files={
            "file": (
                "test.png",
                io.BytesIO(create_png()),
                "image/png"
            )
        }
    )

    assert response.status_code == 200
    assert response.json()["data"]["original_filename"] == "test.png"


def test_invalid_file_type(client):
    response = client.post(
        "/upload",
        files={
            "file": (
                "test.txt",
                io.BytesIO(b"Hello"),
                "text/plain"
            )
        }
    )

    assert response.status_code == 400


def test_oversized_file(client):
    large_content = b"\x89PNG\r\n\x1a\n" + (
        b"A" * (5 * 1024 * 1024 + 1)
    )

    response = client.post(
        "/upload",
        files={
            "file": (
                "large.png",
                io.BytesIO(large_content),
                "image/png"
            )
        }
    )

    assert response.status_code == 413


def test_duplicate_filename(client):
    content = create_png()

    response1 = client.post(
        "/upload",
        files={
            "file": (
                "same.png",
                io.BytesIO(content),
                "image/png"
            )
        }
    )

    response2 = client.post(
        "/upload",
        files={
            "file": (
                "same.png",
                io.BytesIO(content),
                "image/png"
            )
        }
    )

    assert response1.status_code == 200
    assert response2.status_code == 200

    filename1 = response1.json()["data"]["stored_filename"]
    filename2 = response2.json()["data"]["stored_filename"]

    assert filename1 != filename2


def test_empty_file_upload(client):
    response = client.post(
        "/upload",
        files={
            "file": (
                "empty.png",
                io.BytesIO(b""),
                "image/png"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Empty files are not allowed."


def test_invalid_file_signature(client):
    response = client.post(
        "/upload",
        files={
            "file": (
                "fake.png",
                io.BytesIO(b"This is not a PNG file"),
                "image/png"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid file content."


def test_valid_pdf_upload(client):
    pdf_content = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF"

    response = client.post(
        "/upload",
        files={
            "file": (
                "document.pdf",
                io.BytesIO(pdf_content),
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200
    assert response.json()["data"]["original_filename"] == "document.pdf"
    assert response.json()["data"]["content_type"] == "application/pdf"
