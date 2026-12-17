#!/usr/bin/env python3
"""Open baseline for Q8 comparisons: LZ4, Zstandard 3, Zstandard 19 and zlib 6 on your own files.
Usage: python3 baseline.py <folder> <results.csv>     (pip install lz4 zstandard)
In memory, single thread, one compress pass, best-of-three decompress, exact-restore check."""
import csv, hashlib, pathlib, sys, time, zlib
import lz4.block, zstandard

def codecs():
    z3, z19, zd = zstandard.ZstdCompressor(level=3), zstandard.ZstdCompressor(level=19), zstandard.ZstdDecompressor()
    return [("LZ4", lambda b: lz4.block.compress(b, store_size=False), lambda c, n: lz4.block.decompress(c, uncompressed_size=n)),
            ("Zstd-3", z3.compress, lambda c, n: zd.decompress(c, max_output_size=n)),
            ("Zstd-19", z19.compress, lambda c, n: zd.decompress(c, max_output_size=n)),
            ("zlib-6", lambda b: zlib.compress(b, 6), lambda c, n: zlib.decompress(c))]

def main(folder, out):
    files = sorted(p for p in pathlib.Path(folder).rglob("*") if p.is_file())
    with open(out, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["file", "bytes", "sha256", "codec", "stored_bytes", "encode_MBs", "decode_MBs", "exact"])
        for p in files:
            raw = p.read_bytes()
            if not raw: continue
            digest = hashlib.sha256(raw).hexdigest()
            for name, enc, dec in codecs():
                t = time.perf_counter(); packed = enc(raw); e = time.perf_counter() - t
                best = None
                for _ in range(3):
                    t = time.perf_counter(); back = dec(packed, len(raw)); d = time.perf_counter() - t
                    best = d if best is None else min(best, d)
                mbs = lambda s: round(len(raw) / 1e6 / s, 1) if s > 0 else ""
                w.writerow([str(p.relative_to(folder)), len(raw), digest, name, len(packed), mbs(e), mbs(best), back == raw])
            print("done", p.name)

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
