# Dynamic File Compression Utility

**Live demo:** https://dynamic-file-compression-utility-3zkt.onrender.com

A Python tool that inspects a file, picks a suitable lossless codec (zstd, gzip, bz2, lzma or Brotli)
and compresses it. It comes with a command line, a Python API and a Streamlit web app.

## Screenshots 

**Upload a file and choose a mode**

![Home screen of the web app](docs/screenshots/home.png)

**Compression result** for a generated sample CSV: 950.6 KB to 264.8 KB (72.1% saved)

![Compression result](docs/screenshots/result.png)

## Features

- Automatic codec selection from magic bytes, extension, entropy and text ratio
- Modes: `auto`, `fast`, `balanced`, `max`, `ndjson`
- Parallel chunked compression (zstd, gzip, bz2, lzma)
- Folder archiving and optional zstd dictionary training
- SHA-256 manifest for integrity checks in the CLI and API
- Already-compressed or random data is stored unchanged

## How it works

```mermaid
flowchart LR
    A[File] --> B[Detector] --> C[Strategy] --> D[Compressor] --> E[Output + manifest] --> F[Verifier]
```

| Input | Choice in auto mode |
|---|---|
| Already compressed (PNG, JPEG, ZIP...) or random | store |
| `.ndjson`, `.jsonl`, `.csv`, `.tsv`, `.json` | zstd 10 |
| `.html`, `.css`, `.js`, `.svg` under 8 MB | Brotli 9 |
| Other text and logs | zstd 8 |
| Low-entropy binary | lzma 6 |
| Everything else | zstd 6 |

## Getting started

Requires Python 3.10.12+, 3.11.4+ or 3.12+.

```bash
git clone https://github.com/abiya217/dfc-adaptive-compressor.git
cd dfc-adaptive-compressor
python3 -m venv venv && source venv/bin/activate
pip install -e ".[test]"
```

## Web app

```bash
pip install streamlit
streamlit run app.py
```

Then open http://localhost:8501.

## Command line

```bash
dfc compress data.csv
dfc verify data.csv.zst
dfc decompress data.csv.zst -o restored.csv
dfc compress logs/                  # whole folder
dfc bench data.csv                  # compare codecs
dfc train-dict --glob "samples/*.log" -o logs.dict
```

## Python API

```python
from dfc import compress, verify

result = compress("data.csv", mode="fast")
assert verify(result["path"])
```

## Benchmark

A generated 6.5 MB log file, measured on a single CPU core. Results vary with data and hardware.

| Codec | Level | Compressed / original | Speed (MB/s) |
|---|---|---|---|
| zstd | 3 | 0.183 | 110.6 |
| zstd | 10 | 0.157 | 25.3 |
| gzip | 6 | 0.157 | 32.6 |
| bz2 | 9 | 0.099 | 7.7 |
| Brotli | 9 | 0.154 | 8.6 |
| lzma | 6 | 0.118 | 1.2 |

## Testing

```bash
pytest
```

## Project structure

```
app.py            Streamlit web app
dfc/
  detector.py     file inspection
  strategy.py     codec and level selection
  codecs.py       codec wrappers and streaming decompression
  core.py         compress, decompress, verify
  dicttrain.py    dictionary training
  cli.py          command line
tests/            pytest suite
```

## Limitations

- The web app restores files without checking the manifest checksum.
- The web app holds files in memory, so it suits small and medium files.
- Folder mode needs temporary disk space.
- Data compressed with a dictionary needs that dictionary to be restored.
- No encryption, cloud streaming or deduplication yet.

## Web app

    pip install -r requirements.txt
    streamlit run app.py

The earlier Huffman coding version is on the `huffman-version` branch.
