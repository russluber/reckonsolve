"""Checked complete relocation images; no migrations, repairs or score writes."""

import hashlib
import os
from pathlib import Path

from .database import Database
from .location_native import LocationError


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def source_fingerprint(path: Path, prefix_size: int) -> tuple[bytes, str]:
    """Capture only the bytes that may be overwritten and hash the whole file."""
    with path.open("rb") as stream:
        prefix = stream.read(prefix_size)
        stream.seek(0)
        return prefix, hashlib.file_digest(stream, "sha256").hexdigest()


def matches_protected_source(
    path: Path, original: bytes, notice: bytes, expected: str
) -> bool:
    """Accept a retired notice or verify an interrupted prefix overwrite."""
    with path.open("rb") as stream:
        prefix = stream.read(len(notice) + 1)
        if notice.startswith(prefix):
            return True
        if len(original) != len(notice) or len(prefix) < len(original):
            return False
        if any(
            value not in (before, after)
            for value, before, after in zip(
                prefix[: len(original)], original, notice, strict=True
            )
        ):
            return False
        # Reconstruct the original header for hashing only. Never rewrite the file.
        stream.seek(len(original))
        checksum = hashlib.sha256(original)
        return hashlib.file_digest(stream, lambda: checksum).hexdigest() == expected


def snapshot(path: Path) -> bytes:
    database = Database.open_readonly(path)
    try:
        with database.read_snapshot() as connection:
            checks = connection.execute("PRAGMA integrity_check").fetchall()
            if [row[0] for row in checks] != ["ok"]:
                raise LocationError("The journal failed its integrity check.")
            if connection.execute("PRAGMA foreign_key_check").fetchone() is not None:
                raise LocationError("The journal failed its foreign-key check.")
            return connection.serialize()
    finally:
        database.close()


def write_image(path: Path, image: bytes) -> None:
    with path.open("xb") as stream:
        stream.write(image)
        stream.flush()
        os.fsync(stream.fileno())
    verify_image(path, digest(image))


def verify_image(path: Path, expected: str) -> None:
    if file_digest(path) != expected or digest(snapshot(path)) != expected:
        raise LocationError(f"The complete journal copy could not be verified: {path}")
