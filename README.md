# Q8 - game asset compression by R8err

**Built for games. Not just bytes.**

Q8 is a lossless compression SDK designed around game assets and real-time loading. It understands block-compressed GPU textures, mesh buffers and shaders, and it ships with **DN8**, which trains compact compression profiles on a studio's own data.

This repository holds **documentation and benchmark results**. Q8 is a commercial SDK and its source is not published here.

- Website: https://r8err.com
- Developer guide: [guide/DEVELOPER-GUIDE.md](guide/DEVELOPER-GUIDE.md) · https://r8err.com/guide
- Benchmarks: [benchmarks/](benchmarks/README.md) · https://r8err.com/benchmarks
- Per-file results: https://r8err.com/sandbox
- Verify it yourself: [verify/](verify/README.md) · https://r8err.com/verify
- Licensing: https://r8err.com/licensing · hello@r8err.com

## Three modes

| Mode | Use it for | Replaces | Result on 56 game assets |
|---|---|---|---|
| **Horus** | Streaming during play | LZ4 | 2.86% smaller, 1.59× decode speed (8,605 MB/s) |
| **Osiris** | Level loads and asset packages | Zstandard 3 | 9.15% smaller, 1.30× decode speed (1,881 MB/s) |
| **Ra** | Installers, patches, downloads | Zstandard 19 | 5.06% smaller, 1.37× decode speed (1,629 MB/s) |

Each mode has three build strengths: **Quick** for local builds and CI, **Dense** for release builds and **Tuned** for asset-specific searches. Files describe themselves, so one decompress call restores any mode and a package can mix all three.

## Initial benchmark

56 real game assets, 191.55 MB: BC1–BC7 DDS textures, KTX and HDR images and glTF geometry. Linux x86-64, one thread, in memory. All 504 round trips restored byte for byte.

| Preset | Replaces | Q8 size | Rival size | Smaller by | Q8 decode | Rival decode | Decode lead |
|---|---|---:|---:|---:|---:|---:|---:|
| Horus Quick | LZ4 | 127.93 MB | 128.70 MB | **0.60%** | 6,346 MB/s | 5,249 MB/s | **1.21×** |
| Horus Dense | LZ4 | 125.02 MB | 128.70 MB | **2.86%** | 8,605 MB/s | 5,416 MB/s | **1.59×** |
| Horus Tuned | LZ4 | 120.69 MB | 128.70 MB | **6.22%** | 6,035 MB/s | 5,267 MB/s | **1.15×** |
| Osiris Quick | Zstd-3 | 101.51 MB | 109.47 MB | **7.27%** | 2,045 MB/s | 1,455 MB/s | **1.41×** |
| Osiris Dense | Zstd-3 | 99.45 MB | 109.47 MB | **9.15%** | 1,881 MB/s | 1,449 MB/s | **1.30×** |
| Osiris Tuned | Zstd-3 | 98.63 MB | 109.47 MB | **9.91%** | 1,938 MB/s | 1,450 MB/s | **1.34×** |
| Ra Quick | Zstd-19 | 99.53 MB | 99.99 MB | **0.45%** | 1,476 MB/s | 1,186 MB/s | **1.24×** |
| Ra Dense | Zstd-19 | 94.93 MB | 99.99 MB | **5.06%** | 1,629 MB/s | 1,193 MB/s | **1.37×** |
| Ra Tuned | Zstd-19 | 94.93 MB | 99.99 MB | **5.06%** | 1,491 MB/s | 1,101 MB/s | **1.35×** |

On the Silesia reference corpus (211.94 MB), outside Q8's home ground:

| Codec | Stored size | Space saved | Decode | Against | Smaller by | Decode lead |
|---|---:|---:|---:|---|---:|---:|
| LZ4 | 100.88 MB | 52.40% | 3,848 MB/s | | | |
| **Q8 Horus Quick** | 97.13 MB | 54.17% | 5,591 MB/s | LZ4 | **3.71%** | **1.45×** |
| **Q8 Horus Dense** | 90.28 MB | 57.40% | 9,011 MB/s | LZ4 | **10.51%** | **2.34×** |
| zlib 6 | 68.22 MB | 67.81% | 299 MB/s | | | |
| Zstd-3 | 66.14 MB | 68.79% | 1,360 MB/s | | | |
| **Q8 Osiris Dense** | 57.42 MB | 72.91% | 1,829 MB/s | Zstd-3 | **13.18%** | **1.34×** |
| Zstd-19 | 52.89 MB | 75.04% | 1,206 MB/s | | | |
| **Q8 Ra Dense** | 51.65 MB | 75.63% | 1,641 MB/s | Zstd-19 | **2.36%** | **1.36×** |

With a DN8 trained profile on batches of similar files (held-out test files, profile size included):

| Asset batch | Files | Mode | Q8 alone | Q8 + DN8 profile | Extra reduction |
|---|---:|---|---:|---:|---:|
| SPIR-V shaders | 253 | Horus Dense | 532.3 KB | 327.8 KB | **38.42%** |
| Godot scenes & resources | 256 | Horus Dense | 595.1 KB | 413.6 KB | **30.50%** |
| SPIR-V shaders | 253 | Osiris Dense | 303.5 KB | 297.5 KB | **1.98%** |
| Godot scenes & resources | 256 | Osiris Dense | 395.6 KB | 390.4 KB | **1.31%** |
| Godot scenes & resources | 256 | Ra Dense | 347.9 KB | 332.5 KB | **4.43%** |

Full tables, per-set breakdowns, the corpus manifest and the method are in [benchmarks/](benchmarks/README.md).

## Integration in short

```c
#include "q8.h"

q8_config cfg = q8_config_for(Q8_MODE_HORUS, Q8_STRENGTH_DENSE);
size_t cap = 0, work = 0, packed = 0;
q8_bound(size, cfg, &cap, &work);
q8_compress(src, size, NULL, 0, dst, cap, ws, work, cfg, &packed);

q8_info info;
q8_inspect(frame, packed, Q8_GAME_MAX, &info);
q8_decompress(frame, packed, out, info.raw_size, ws, info.workspace_size, Q8_GAME_MAX, &written);
```

- One C header, a static or shared library and a command-line tool.
- Settings are passed per call: change mode or strength per asset at any time.
- Output and workspace buffers are yours; codec memory can go through your engine's allocator.
- Byte-identical output on Linux, Windows, Android, ARM64 and WebAssembly.

The [developer guide](guide/DEVELOPER-GUIDE.md) covers memory, threading, DN8 profiles, the web build and platform verification.

## Licensing

Q8 is free for studios earning under US$250k a year. Studio, multi-title and studio-wide licences are quoted on request; every platform is included and there are no royalties.

R8err is also open to an exclusive strategic acquisition of the Q8 technology. Qualified organisations can request a 14-day evaluation SDK under a mutual NDA.

Start at https://r8err.com/licensing.

## Benchmark your own assets

[benchmarks/baseline.py](benchmarks/baseline.py) measures LZ4, Zstandard 3, Zstandard 19 and zlib on any folder with a simple in-memory measurement loop, and writes a CSV. Run it on your build, then request an evaluation at https://r8err.com/licensing to get the matching Q8 and DN8 figures for the same files.

## Contact

hello@r8err.com · https://x.com/r8err8

© R8err 2026. Q8, DN8, Horus, Osiris and Ra are product names of R8err.
