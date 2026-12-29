"""Command-line interface."""
import argparse
import sys
import tempfile
import time
from pathlib import Path

from .core import compress, decompress, verify
from .dicttrain import train_dict
from .strategy import CODECS, MODES


def bench(path):
    print(f"{'codec':8}{'level':>6}{'ratio':>8}{'comp MB/s':>11}")
    size = Path(path).stat().st_size
    with tempfile.TemporaryDirectory() as tmp:
        for codec, level in [("zstd", 3), ("zstd", 10), ("gzip", 6), ("bz2", 9),
                             ("brotli", 9), ("lzma", 6)]:
            start = time.perf_counter()
            m = compress(path, Path(tmp) / f"{codec}{level}", codec=codec, level=level)
            speed = size / 1e6 / (time.perf_counter() - start)
            print(f"{codec:8}{level:>6}{m['out_bytes'] / max(size, 1):>8.3f}{speed:>11.1f}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="dfc", description="Content-aware file compressor")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("compress", help="compress a file or folder")
    c.add_argument("path")
    c.add_argument("-o", "--output")
    c.add_argument("--mode", choices=MODES, default="auto")
    c.add_argument("--codec", choices=CODECS)
    c.add_argument("--level", type=int)
    c.add_argument("--threads", type=int)
    c.add_argument("--dict", dest="dict_path")
    c.add_argument("--force", action="store_true")
    d = sub.add_parser("decompress", help="restore a file or folder")
    d.add_argument("path")
    d.add_argument("-o", "--output")
    d.add_argument("--max-bytes", type=int)
    d.add_argument("--force", action="store_true")
    sub.add_parser("verify", help="check integrity").add_argument("path")
    sub.add_parser("bench", help="compare codecs on a file").add_argument("path")
    t = sub.add_parser("train-dict", help="train a zstd dictionary")
    t.add_argument("--glob", default="samples/*.log")
    t.add_argument("--size", type=int, default=16 * 1024)
    t.add_argument("-o", "--output", default="dfc.dict")
    a = ap.parse_args(argv)

    try:
        if a.cmd == "compress":
            m = compress(a.path, a.output, a.mode, a.codec, a.level, a.threads,
                         a.dict_path, a.force)
            ratio = m["out_bytes"] / m["orig_bytes"] if m["orig_bytes"] else 1
            print(f"{m['path']}\n  codec={m['codec']} level={m['level']} ({m['reason']})\n"
                  f"  {m['orig_bytes']:,} -> {m['out_bytes']:,} bytes "
                  f"(ratio {ratio:.3f}) in {m['seconds']}s")
        elif a.cmd == "decompress":
            print(decompress(a.path, a.output, a.force, a.max_bytes))
        elif a.cmd == "verify":
            ok = verify(a.path)
            print("OK" if ok else "FAIL")
            return 0 if ok else 1
        elif a.cmd == "bench":
            bench(a.path)
        else:
            print(train_dict(a.glob, a.size, a.output))
    except Exception as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0
