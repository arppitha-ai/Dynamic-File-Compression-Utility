"""Compress, decompress and verify, with a .dfc.json manifest for each output."""
import hashlib
import json
import os
import tarfile
import tempfile
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import brotli
import zstandard as zstd

from .codecs import PARALLEL, SUFFIX, compress_block, decompress_stream
from .strategy import choose


def _read_chunks(f, size, split_lines):
    while chunk := f.read(size):
        if split_lines and not chunk.endswith(b"\n"):
            chunk += f.readline()  # keep each record inside one frame
        yield chunk


def _encode(src, dst, plan, threads, zdict, split_lines):
    """Write the compressed file and return the SHA-256 of the original bytes."""
    digest = hashlib.sha256()
    with open(src, "rb") as fi, open(dst, "wb") as fo:
        def chunks():
            for chunk in _read_chunks(fi, plan.chunk, split_lines):
                digest.update(chunk)
                yield chunk

        if plan.codec == "store":
            for chunk in chunks():
                fo.write(chunk)
        elif plan.codec == "brotli":
            enc = brotli.Compressor(quality=plan.level)
            for chunk in chunks():
                fo.write(enc.process(chunk))
            fo.write(enc.finish())
        else:
            assert plan.codec in PARALLEL
            with ThreadPoolExecutor(threads) as pool:
                queue, wrote = deque(), False
                for chunk in chunks():
                    queue.append(pool.submit(compress_block, chunk, plan.codec, plan.level, zdict))
                    wrote = True
                    if len(queue) >= threads * 2:  # bound memory use
                        fo.write(queue.popleft().result())
                while queue:
                    fo.write(queue.popleft().result())
                if not wrote:
                    fo.write(compress_block(b"", plan.codec, plan.level, zdict))
    return digest.hexdigest()


def _load_dict(path):
    return zstd.ZstdCompressionDict(Path(path).read_bytes()) if path else None


def compress(src, dst=None, mode="auto", codec=None, level=None, threads=None,
             dict_path=None, force=False) -> dict:
    src = Path(src).resolve()
    if not src.exists():
        raise FileNotFoundError(src)
    threads = max(1, threads or os.cpu_count() or 1)
    start = time.perf_counter()

    with tempfile.TemporaryDirectory() as tmp:
        is_dir = src.is_dir()
        data = src
        if is_dir:  # batch mode: tar first, then compress as one stream
            data = Path(tmp) / (src.name + ".tar")
            with tarfile.open(data, "w") as tar:
                tar.add(src, arcname=src.name)

        plan = choose(data, mode, codec, level)
        if dict_path:
            if codec not in (None, "zstd"):
                raise ValueError("dictionaries only work with zstd")
            plan.codec, plan.reason = "zstd", "trained dictionary"
            plan.level = level if level is not None else 10

        base = src.name + (".tar" if is_dir else "")
        out = Path(dst) if dst else src.parent / (base + SUFFIX[plan.codec])
        manifest_path = Path(f"{out}.dfc.json")
        if out.resolve() == src:
            raise ValueError("output must differ from the source")
        if not force and (out.exists() or manifest_path.exists()):
            raise FileExistsError(f"{out} already exists (use --force)")

        zdict = _load_dict(dict_path)
        part = Path(f"{out}.part")
        try:
            sha = _encode(data, part, plan, threads, zdict, mode == "ndjson")
            # Never ship an output bigger than the input.
            if not codec and plan.codec != "store" and part.stat().st_size >= data.stat().st_size:
                plan.codec, plan.level, plan.reason = "store", 0, "compression did not help"
                zdict, dict_path = None, None
                if not dst:
                    out = src.parent / (base + ".store")
                    manifest_path = Path(f"{out}.dfc.json")
                    if not force and out.exists():
                        raise FileExistsError(f"{out} already exists (use --force)")
                sha = _encode(data, part, plan, threads, None, False)
            os.replace(part, out)
        finally:
            part.unlink(missing_ok=True)

        manifest = {
            "name": src.name, "output": out.name, "archive": is_dir,
            "codec": plan.codec, "level": plan.level, "reason": plan.reason,
            "dictionary": str(Path(dict_path).resolve()) if dict_path else None,
            "sha256": sha, "orig_bytes": data.stat().st_size, "out_bytes": out.stat().st_size,
            "seconds": round(time.perf_counter() - start, 3),
        }
    manifest_path.write_text(json.dumps(manifest, indent=2))
    return {**manifest, "path": str(out), "manifest": str(manifest_path)}


def _restore(src, target, max_bytes=None):
    """Decompress src into target and check it against the manifest."""
    manifest_path = Path(f"{src}.dfc.json")
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else None
    if manifest:
        codec, zdict = manifest["codec"], _load_dict(manifest.get("dictionary"))
    else:
        codec = next((c for c, s in SUFFIX.items() if src.suffix == s), None)
        zdict = None
        if codec is None:
            raise ValueError(f"unknown extension: {src.suffix}")
    digest, total = hashlib.sha256(), 0
    with open(src, "rb") as fi, open(target, "wb") as fo:
        for piece in decompress_stream(fi, codec, zdict):
            total += len(piece)
            if max_bytes and total > max_bytes:
                raise ValueError("output exceeds --max-bytes limit")
            digest.update(piece)
            fo.write(piece)
    if manifest and digest.hexdigest() != manifest["sha256"]:
        raise ValueError("checksum mismatch: file is corrupted")
    return manifest


def decompress(src, dst=None, force=False, max_bytes=None) -> str:
    """Restore a file, or extract a folder archive into the directory dst."""
    src = Path(src).resolve()
    with tempfile.TemporaryDirectory(dir=Path(dst).parent if dst else src.parent) as tmp:
        part = Path(tmp) / "data"
        manifest = _restore(src, part, max_bytes)
        if manifest and manifest["archive"]:
            dest = Path(dst) if dst else src.parent
            root = dest / Path(manifest["name"]).name
            if root.exists() and not force:
                raise FileExistsError(f"{root} already exists (use --force or -o)")
            with tarfile.open(part) as tar:
                tar.extractall(dest, filter="data")  # blocks path traversal
            return str(root)
        out = Path(dst) if dst else src.with_suffix("")
        if out.exists() and not force:
            raise FileExistsError(f"{out} already exists (use --force or -o)")
        os.replace(part, out)
    return str(out)


def verify(path) -> bool:
    """Round-trip check. Accepts the compressed file or its manifest."""
    src = Path(str(path).removesuffix(".dfc.json")).resolve()
    if not Path(f"{src}.dfc.json").exists():
        raise FileNotFoundError(f"no manifest for {src}")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            _restore(src, Path(tmp) / "data")
        return True
    except Exception:
        return False
