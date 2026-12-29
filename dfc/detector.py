"""Identify a file from its magic bytes, extension and a small sample."""
import math
import mimetypes
from collections import Counter
from pathlib import Path

SAMPLE = 64 * 1024
MAGIC = {
    b"\x1f\x8b": "gzip", b"BZh": "bz2", b"\xfd7zXZ\x00": "xz", b"\x28\xb5\x2f\xfd": "zstd",
    b"\xff\xd8\xff": "jpeg", b"\x89PNG\r\n\x1a\n": "png", b"PK\x03\x04": "zip",
    b"7z\xbc\xaf\x27\x1c": "7z", b"Rar!": "rar", b"GIF8": "gif", b"PAR1": "parquet",
}


def magic_type(head: bytes):
    if head[4:8] == b"ftyp":
        return "mp4"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp"
    return next((name for sig, name in MAGIC.items() if head.startswith(sig)), None)


def entropy(data: bytes) -> float:
    """Shannon entropy in bits per byte (0 to 8)."""
    total = len(data)
    return -sum(n / total * math.log2(n / total) for n in Counter(data).values()) if total else 0.0


def inspect(path) -> dict:
    path = Path(path)
    size = path.stat().st_size
    with path.open("rb") as f:
        head = f.read(SAMPLE)
        sample = head
        # Also sample the middle and end: headers alone can mislead.
        if size > 3 * SAMPLE:
            for offset in (size // 2, size - SAMPLE):
                f.seek(offset)
                sample += f.read(SAMPLE)
    # Bytes >= 128 count as text so that UTF-8 (Malayalam, Hindi) is recognised.
    printable = sum(b >= 32 or b in (9, 10, 13) for b in sample)
    return {
        "size": size,
        "magic": magic_type(head),
        "mime": mimetypes.guess_type(path.name)[0] or "application/octet-stream",
        "ext": path.suffix.lower(),
        "entropy": entropy(sample),
        "text_ratio": printable / len(sample) if sample else 0.0,
    }
