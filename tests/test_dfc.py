import os

import pytest

from dfc import choose, compress, decompress, train_dict, verify

TEXT = b"".join(b"2026-12-28 INFO request id=%d status=200\n" % i for i in range(150_000))


def make(tmp_path, name, data):
    path = tmp_path / name
    path.write_bytes(data)
    return path


@pytest.mark.parametrize("codec", ["zstd", "gzip", "bz2", "lzma", "brotli", "store"])
def test_roundtrip_multi_chunk(tmp_path, codec):
    src = make(tmp_path, "app.log", TEXT)  # larger than one 4 MB chunk
    m = compress(src, codec=codec, level=None, threads=4)
    assert verify(m["path"])
    out = decompress(m["path"], tmp_path / "restored")
    assert open(out, "rb").read() == TEXT


@pytest.mark.parametrize("data", [b"", b"x", os.urandom(100_000)])
def test_edge_inputs(tmp_path, data):
    m = compress(make(tmp_path, "f.bin", data))
    assert m["codec"] == "store"
    assert open(decompress(m["path"], tmp_path / "r"), "rb").read() == data


def test_strategy(tmp_path):
    assert choose(make(tmp_path, "a.csv", b"a,b\n1,2\n" * 100)).level == 10
    assert choose(make(tmp_path, "a.png", b"\x89PNG\r\n\x1a\n" + bytes(50))).codec == "store"


@pytest.mark.parametrize("codec", ["zstd", "gzip", "brotli"])
def test_truncation_detected(tmp_path, codec):
    m = compress(make(tmp_path, "a.log", TEXT), codec=codec)
    path = tmp_path / m["output"]
    path.write_bytes(path.read_bytes()[:-20])
    assert not verify(path)
    with pytest.raises(Exception):
        decompress(path, tmp_path / "r")
    assert not (tmp_path / "r").exists()


def test_no_overwrite(tmp_path):
    m = compress(make(tmp_path, "a.log", TEXT))
    with pytest.raises(FileExistsError):
        decompress(m["path"])


def test_folder(tmp_path):
    folder = tmp_path / "logs"
    folder.mkdir()
    for i in range(20):
        make(folder, f"{i}.log", TEXT[:2000])
    m = compress(folder)
    decompress(m["path"], tmp_path / "out")
    assert (tmp_path / "out/logs/7.log").read_bytes() == TEXT[:2000]


def test_dictionary(tmp_path):
    for i in range(200):
        make(tmp_path, f"{i}.log", TEXT[i * 1000:i * 1000 + 1500])
    d = train_dict(str(tmp_path / "*.log"), size=4096, out=tmp_path / "d.dict")
    m = compress(tmp_path / "3.log", dict_path=d)
    assert verify(m["path"])
