#!/usr/bin/env python3
"""Q8 verification kit: the open baselines on the real game assets behind the published Q8 results.

  pip install lz4 zstandard
  python3 run-pack.py sponza          # or ktx, bistro
  python3 run-pack.py bistro --bistro-zip Bistro_v5_2.zip    # use a copy you already downloaded

Fetches each file of the pack from its original public source, checks it against the SHA-256 in packs.json,
then measures LZ4, Zstandard 3, Zstandard 19 and zlib 6 in memory on one thread (one compress pass, best of
three decompress passes, exact-restore check). Writes q8-verify-<pack>.csv, which you can load at
https://r8err.com/verify to see your numbers beside the recorded Q8 sizes for the same bytes.

This file contains no Q8 code. To run Q8 on these files or your own build, request the evaluation SDK at
https://r8err.com/licensing."""
import argparse, csv, hashlib, io, json, sys, time, urllib.request, zipfile, zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent


class RemoteFile:
    """Seekable read-only view of a URL using HTTP range requests, so one texture can be read out of a large ZIP."""
    def __init__(self, url, chunk=8 << 20):
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD")) as r:
            self.url, self.size = r.geturl(), int(r.headers["Content-Length"])
        self.pos, self.chunk, self.start, self.buf = 0, chunk, 0, b""
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos
    def read(self, n=-1):
        if n < 0: n = self.size - self.pos
        n = min(n, self.size - self.pos)
        if n <= 0: return b""
        if not (self.start <= self.pos and self.pos + n <= self.start + len(self.buf)):
            end = min(self.size, self.pos + max(n, self.chunk)) - 1
            req = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{end}"})
            with urllib.request.urlopen(req) as r:
                if r.status != 206: raise OSError("server did not honour the range request; download the ZIP and pass --bistro-zip")
                self.start, self.buf = self.pos, r.read()
        out = self.buf[self.pos - self.start:self.pos - self.start + n]
        self.pos += len(out)
        return out


def codecs():
    import lz4.block, zstandard
    z3, z19, zd = zstandard.ZstdCompressor(level=3), zstandard.ZstdCompressor(level=19), zstandard.ZstdDecompressor()
    return [("LZ4", lambda b: lz4.block.compress(b, store_size=False), lambda c, n: lz4.block.decompress(c, uncompressed_size=n)),
            ("Zstd-3", z3.compress, lambda c, n: zd.decompress(c, max_output_size=n)),
            ("Zstd-19", z19.compress, lambda c, n: zd.decompress(c, max_output_size=n)),
            ("zlib-6", lambda b: zlib.compress(b, 6), lambda c, n: zlib.decompress(c))]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pack")
    ap.add_argument("--work", default="q8-verify-work")
    ap.add_argument("--bistro-zip", help="local copy of Bistro_v5_2.zip (otherwise only the needed textures are fetched)")
    a = ap.parse_args()
    kit = json.loads((HERE / "packs.json").read_text())
    pack = next((p for p in kit["packs"] if p["id"] == a.pack), None)
    if not pack:
        sys.exit("pack must be one of: " + ", ".join(p["id"] for p in kit["packs"]))
    folder = Path(a.work) / a.pack
    folder.mkdir(parents=True, exist_ok=True)
    archives = {}
    def archive(name):
        if name not in archives:
            archives[name] = zipfile.ZipFile(a.bistro_zip if a.bistro_zip else RemoteFile(kit["zips"][name]["url"]))
        return archives[name]
    data = []
    for f in pack["files"]:
        target = folder / f["file"].replace("/", "__")
        if not target.exists() or hashlib.sha256(target.read_bytes()).hexdigest() != f["sha256"]:
            print("fetching", f["file"], flush=True)
            if "url" in f:
                with urllib.request.urlopen(f["url"]) as r: target.write_bytes(r.read())
            else:
                target.write_bytes(archive(f["zip"]).read(f["member"]))
        raw = target.read_bytes()
        if len(raw) != f["bytes"] or hashlib.sha256(raw).hexdigest() != f["sha256"]:
            sys.exit(f["file"] + ": SHA-256 does not match packs.json")
        data.append((f, raw))
    out, totals = Path(f"q8-verify-{a.pack}.csv"), {}
    with out.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["file", "bytes", "sha256", "codec", "stored_bytes", "encode_MBs", "decode_MBs", "exact"])
        for f, raw in data:
            for name, enc, dec in codecs():
                t = time.perf_counter(); packed = enc(raw); e = time.perf_counter() - t
                best = None
                for _ in range(3):
                    t = time.perf_counter(); back = dec(packed, len(raw)); d = time.perf_counter() - t
                    best = d if best is None else min(best, d)
                if back != raw: sys.exit(name + ": restore mismatch on " + f["file"])
                mbs = lambda s: round(len(raw) / 1e6 / s, 1) if s > 0 else ""
                w.writerow([f["file"], len(raw), f["sha256"], name, len(packed), mbs(e), mbs(best), True])
                totals[name] = totals.get(name, 0) + len(packed)
            print("done", f["file"], flush=True)
    raw_total = sum(len(r) for _, r in data)
    print(f"\n{pack['name']}: {len(data)} files, {raw_total / 1e6:.2f} MB, every file restored exactly\n")
    print(f"{'Q8 preset (recorded)':24}{'Q8':>11}{'Replaces':>10}{'Your run':>12}{'Recorded':>12}   Q8 smaller by")
    for r in pack["recorded"]:
        mine = totals[r["rival"]]
        print(f"{r['preset']:24}{r['stored'] / 1e6:>8.2f} MB{r['rival']:>10}{mine / 1e6:>9.2f} MB{r['rivalStored'] / 1e6:>9.2f} MB   {100 * (1 - r['stored'] / mine):.2f}%")
    print(f"\nSaved {out}. Load it at https://r8err.com/verify to compare and share your results.")


if __name__ == "__main__":
    main()
