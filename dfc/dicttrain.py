"""Train a zstd dictionary from many small, similar files."""
from glob import glob
from pathlib import Path

import zstandard as zstd


def train_dict(pattern="samples/*.log", size=16 * 1024, out="dfc.dict", chunk=4096) -> str:
    samples = []
    for name in glob(pattern, recursive=True):
        data = Path(name).read_bytes()
        samples += [data[i:i + chunk] for i in range(0, len(data), chunk)]
    if len(samples) < 10:
        raise ValueError("need at least 10 samples (more is much better)")
    Path(out).write_bytes(zstd.train_dictionary(size, samples).as_bytes())
    return out
