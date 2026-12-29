"""Web interface for dfc. Run with: streamlit run app.py"""
import tempfile
from pathlib import Path

import streamlit as st

from dfc import compress, decompress
from dfc.strategy import MODES

st.set_page_config(page_title="dfc file compressor")
st.title("Compress a file")
st.write("Upload a file. dfc inspects its contents and picks the codec for you.")
pack, restore = st.tabs(["Compress", "Restore"])

with pack:
    mode = st.radio("Mode", [m for m in MODES if m != "ndjson"], horizontal=True,
                    help="fast favours speed, max favours the smallest file")
    up = st.file_uploader("File to compress")
    if up:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / Path(up.name).name
            src.write_bytes(up.getvalue())
            try:
                m = compress(src, mode=mode, force=True)
                data = Path(m["path"]).read_bytes()
            except Exception as e:
                st.error(f"Could not compress this file: {e}")
            else:
                saved = 1 - m["out_bytes"] / m["orig_bytes"] if m["orig_bytes"] else 0
                a, b, c = st.columns(3)
                a.metric("Original", f"{m['orig_bytes'] / 1024:,.1f} KB")
                b.metric("Compressed", f"{m['out_bytes'] / 1024:,.1f} KB")
                c.metric("Space saved", f"{saved:.1%}")
                st.write(f"Used **{m['codec']}**, level {m['level']}: {m['reason']}.")
                st.download_button("Download compressed file", data, m["output"])

with restore:
    packed = st.file_uploader("Compressed file", type=["zst", "gz", "bz2", "xz", "br", "store"])
    if packed:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / Path(packed.name).name
            src.write_bytes(packed.getvalue())
            try:
                out = Path(decompress(src, max_bytes=500 * 1024 * 1024))
                st.download_button("Download restored file", out.read_bytes(), out.name)
            except Exception as e:
                st.error(f"Could not restore this file: {e}")
