"""Turn detection signals into a compression plan. All tuning lives here."""
from dataclasses import dataclass

from .detector import inspect

CODECS = ("zstd", "gzip", "bz2", "lzma", "brotli", "store")
MODES = ("auto", "fast", "balanced", "max", "ndjson")
DEFAULT_LEVEL = {"zstd": 6, "gzip": 6, "bz2": 9, "lzma": 6, "brotli": 7, "store": 0}
MB = 1 << 20


@dataclass
class Plan:
    codec: str
    level: int
    chunk: int
    reason: str


def choose(path, mode="auto", codec=None, level=None) -> Plan:
    info = inspect(path)

    def plan(name, lvl, reason, chunk=4 * MB):
        return Plan(name, lvl, chunk, reason)

    if codec:
        return plan(codec, DEFAULT_LEVEL[codec] if level is None else level, "chosen by user")

    if info["size"] == 0:
        result = plan("store", 0, "empty file")
    elif info["magic"]:
        result = plan("store", 0, f"already compressed ({info['magic']})")
    elif info["entropy"] > 7.9 and info["size"] > 4096:
        result = plan("store", 0, "looks random or encrypted")
    elif mode == "fast":
        result = plan("zstd", 3, "fast mode", MB)
    elif mode == "max":
        result = plan("lzma", 9, "maximum ratio mode", 16 * MB)
    elif mode == "balanced":
        result = plan("zstd", 6, "balanced mode")
    elif mode == "ndjson" or info["ext"] in (".ndjson", ".jsonl"):
        result = plan("zstd", 10, "newline-delimited JSON")
    elif info["ext"] in (".html", ".css", ".js", ".svg") and info["size"] < 8 * MB:
        result = plan("brotli", 9, "web asset")
    elif info["ext"] in (".csv", ".tsv", ".json"):
        result = plan("zstd", 10, "structured text")
    elif info["text_ratio"] > 0.95:
        result = plan("zstd", 8, "text or log")
    elif info["entropy"] < 6:
        result = plan("lzma", 6, "low-entropy binary", 8 * MB)
    else:
        result = plan("zstd", 6, "general binary")

    if level is not None and result.codec != "store":
        result.level = level
    return result
