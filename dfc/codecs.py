"""One interface over five codecs, for chunked compression and streaming decompression."""
import bz2
import gzip
import lzma
import zlib

import brotli
import zstandard as zstd

SUFFIX = {"zstd": ".zst", "gzip": ".gz", "bz2": ".bz2", "lzma": ".xz",
          "brotli": ".br", "store": ".store"}
# These formats allow independently compressed frames to be concatenated.
PARALLEL = {"zstd", "gzip", "bz2", "lzma"}


def compress_block(data, codec, level, zdict=None):
    """Compress one chunk into a complete, self-contained frame."""
    if codec == "zstd":
        return zstd.ZstdCompressor(level=level, dict_data=zdict, write_checksum=True).compress(data)
    if codec == "gzip":
        return gzip.compress(data, compresslevel=level, mtime=0)
    if codec == "bz2":
        return bz2.compress(data, level)
    return lzma.compress(data, preset=level)


def _new_decoder(codec, zdict):
    if codec == "zstd":
        return zstd.ZstdDecompressor(dict_data=zdict).decompressobj()
    if codec == "gzip":
        return zlib.decompressobj(wbits=31)
    if codec == "bz2":
        return bz2.BZ2Decompressor()
    return lzma.LZMADecompressor()


def decompress_stream(src, codec, zdict=None, read_size=64 * 1024):
    """Yield decompressed pieces; raise ValueError if the input is truncated."""
    if codec == "store":
        yield from iter(lambda: src.read(1 << 20), b"")
        return
    if codec == "brotli":
        dec = brotli.Decompressor()
        for block in iter(lambda: src.read(read_size), b""):
            yield dec.process(block)
        if not dec.is_finished():
            raise ValueError("truncated brotli stream")
        return
    dec, pending = _new_decoder(codec, zdict), False
    for block in iter(lambda: src.read(read_size), b""):
        while block:
            yield dec.decompress(block)
            pending = not dec.eof
            if pending:
                break
            block = dec.unused_data
            dec = _new_decoder(codec, zdict)
    if pending:
        raise ValueError(f"truncated {codec} stream")
