import json
import os
import struct
from pathlib import Path
import rle, huffman, lz77

MAGIC = b"KRES1"
CODECS = {"RLE": rle, "Huffman": huffman, "LZ77": lz77}

def _pack(entries, output_path, mode, algorithm):
    public_entries = [
        {key: value for key, value in entry.items() if key != "_payload"}
        for entry in entries
    ]
    header = {"mode": mode, "algorithm": algorithm, "entries": public_entries}
    raw_header = json.dumps(header, separators=(",", ":")).encode("utf-8")
    with open(output_path, "wb") as f:
        f.write(MAGIC)
        f.write(struct.pack(">I", len(raw_header)))
        f.write(raw_header)
        for entry in entries:
            f.write(entry["_payload"])

def compress_files(paths, output_path, algorithm):
    if algorithm not in CODECS:
        raise ValueError("Algoritma tidak dikenal.")
    codec = CODECS[algorithm]
    entries = []
    for path in paths:
        p = Path(path)
        data = p.read_bytes()
        payload, metadata = codec.compress(data)
        entries.append({
            "path": p.name,
            "original_size": len(data),
            "compressed_size": len(payload),
            "metadata": metadata,
            "_payload": payload
        })
    _pack(entries, output_path, "files", algorithm)

def compress_folder(folder, output_path, algorithm):
    if algorithm not in CODECS:
        raise ValueError("Algoritma tidak dikenal.")
    root = Path(folder)
    codec = CODECS[algorithm]
    entries = []
    for p in sorted(root.rglob("*")):
        if p.is_file():
            data = p.read_bytes()
            payload, metadata = codec.compress(data)
            entries.append({
                "path": p.relative_to(root).as_posix(),
                "original_size": len(data),
                "compressed_size": len(payload),
                "metadata": metadata,
                "_payload": payload
            })
    _pack(entries, output_path, "folder", algorithm)

def inspect_archive(path):
    with open(path, "rb") as f:
        if f.read(len(MAGIC)) != MAGIC:
            raise ValueError("File bukan arsip KRES yang valid.")
        raw_len = f.read(4)
        if len(raw_len) != 4:
            raise ValueError("Header arsip tidak lengkap.")
        header_len = struct.unpack(">I", raw_len)[0]
        header = json.loads(f.read(header_len).decode("utf-8"))
        payloads = []
        for entry in header["entries"]:
            payload = f.read(entry["compressed_size"])
            if len(payload) != entry["compressed_size"]:
                raise ValueError("Isi arsip tidak lengkap.")
            payloads.append(payload)
    return header, payloads

def decompress_archive(path, output_folder):
    header, payloads = inspect_archive(path)
    codec_name = header.get("algorithm")
    if codec_name not in CODECS:
        raise ValueError("Algoritma pada arsip tidak dikenal.")
    codec = CODECS[codec_name]
    destination = Path(output_folder)
    destination.mkdir(parents=True, exist_ok=True)
    written = []
    for entry, payload in zip(header["entries"], payloads):
        relative = Path(entry["path"])
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("Path di dalam arsip tidak aman.")
        output = destination / relative
        output.parent.mkdir(parents=True, exist_ok=True)
        data = codec.decompress(payload, entry["metadata"], entry["original_size"])
        output.write_bytes(data)
        written.append(str(output))
    return header, written
