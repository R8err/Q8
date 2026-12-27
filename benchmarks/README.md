# Q8 benchmarks

All figures come from the delivered Q8 SDK on Linux x86-64, one thread, in memory. Rivals are official LZ4 1.9.4 and Zstandard 1.5.7 (levels 3 and 19), and zlib level 6. Sizes are complete stored files. A result is counted only after the restored output matches the original byte for byte.

## 1. Game asset corpus — 56 files, 191.55 MB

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

Decode is the streaming path for verified packages. Data: [q8-game-corpus-results.csv](q8-game-corpus-results.csv). Inputs: [q8-game-corpus-manifest.csv](q8-game-corpus-manifest.csv) lists every file with its size and SHA-256.

### By asset set

**KTX & HDR texture samples** — 16 files, 31.72 MB

| Preset | Replaces | Q8 size | Rival size | Smaller by |
|---|---|---:|---:|---:|
| Horus Quick | LZ4 | 30.85 MB | 30.96 MB | **0.37%** |
| Horus Dense | LZ4 | 30.74 MB | 30.96 MB | **0.70%** |
| Horus Tuned | LZ4 | 30.74 MB | 30.96 MB | **0.70%** |
| Osiris Quick | Zstd-3 | 30.03 MB | 30.24 MB | **0.70%** |
| Osiris Dense | Zstd-3 | 30.03 MB | 30.24 MB | **0.70%** |
| Osiris Tuned | Zstd-3 | 29.93 MB | 30.24 MB | **1.03%** |
| Ra Quick | Zstd-19 | 29.81 MB | 29.88 MB | **0.23%** |
| Ra Dense | Zstd-19 | 29.74 MB | 29.88 MB | **0.47%** |
| Ra Tuned | Zstd-19 | 29.74 MB | 29.88 MB | **0.47%** |

**Bistro — base colour textures** — 18 files, 55.93 MB

| Preset | Replaces | Q8 size | Rival size | Smaller by |
|---|---|---:|---:|---:|
| Horus Quick | LZ4 | 32.47 MB | 32.86 MB | **1.19%** |
| Horus Dense | LZ4 | 30.48 MB | 32.86 MB | **7.24%** |
| Horus Tuned | LZ4 | 27.98 MB | 32.86 MB | **14.85%** |
| Osiris Quick | Zstd-3 | 20.52 MB | 24.56 MB | **16.46%** |
| Osiris Dense | Zstd-3 | 19.92 MB | 24.56 MB | **18.91%** |
| Osiris Tuned | Zstd-3 | 19.71 MB | 24.56 MB | **19.77%** |
| Ra Quick | Zstd-19 | 20.31 MB | 20.34 MB | **0.16%** |
| Ra Dense | Zstd-19 | 18.59 MB | 20.34 MB | **8.58%** |
| Ra Tuned | Zstd-19 | 18.59 MB | 20.34 MB | **8.58%** |

**Bistro — normal maps** — 16 files, 89.48 MB

| Preset | Replaces | Q8 size | Rival size | Smaller by |
|---|---|---:|---:|---:|
| Horus Quick | LZ4 | 53.28 MB | 53.53 MB | **0.46%** |
| Horus Dense | LZ4 | 52.49 MB | 53.53 MB | **1.94%** |
| Horus Tuned | LZ4 | 52.49 MB | 53.53 MB | **1.94%** |
| Osiris Quick | Zstd-3 | 43.19 MB | 46.09 MB | **6.30%** |
| Osiris Dense | Zstd-3 | 42.35 MB | 46.09 MB | **8.11%** |
| Osiris Tuned | Zstd-3 | 41.83 MB | 46.09 MB | **9.25%** |
| Ra Quick | Zstd-19 | 41.82 MB | 41.95 MB | **0.31%** |
| Ra Dense | Zstd-19 | 39.52 MB | 41.95 MB | **5.78%** |
| Ra Tuned | Zstd-19 | 39.52 MB | 41.95 MB | **5.78%** |

**Sponza — unseen holdout scene** — 6 files, 14.43 MB

| Preset | Replaces | Q8 size | Rival size | Smaller by |
|---|---|---:|---:|---:|
| Horus Quick | LZ4 | 11.33 MB | 11.34 MB | **0.16%** |
| Horus Dense | LZ4 | 11.31 MB | 11.34 MB | **0.33%** |
| Horus Tuned | LZ4 | 9.47 MB | 11.34 MB | **16.48%** |
| Osiris Quick | Zstd-3 | 7.77 MB | 8.57 MB | **9.35%** |
| Osiris Dense | Zstd-3 | 7.15 MB | 8.57 MB | **16.62%** |
| Osiris Tuned | Zstd-3 | 7.16 MB | 8.57 MB | **16.50%** |
| Ra Quick | Zstd-19 | 7.60 MB | 7.82 MB | **2.80%** |
| Ra Dense | Zstd-19 | 7.08 MB | 7.82 MB | **9.49%** |
| Ra Tuned | Zstd-19 | 7.08 MB | 7.82 MB | **9.49%** |

## 2. Silesia reference corpus — 12 files, 211.94 MB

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

Data: [q8-silesia-results.csv](q8-silesia-results.csv).

## 3. DN8 batch profiles

One profile per asset family, trained on files from different projects than the test files. The profile's own size is included.

| Asset batch | Files | Mode | Q8 alone | Q8 + DN8 profile | Extra reduction |
|---|---:|---|---:|---:|---:|
| SPIR-V shaders | 253 | Horus Dense | 532.3 KB | 327.8 KB | **38.42%** |
| Godot scenes & resources | 256 | Horus Dense | 595.1 KB | 413.6 KB | **30.50%** |
| SPIR-V shaders | 253 | Osiris Dense | 303.5 KB | 297.5 KB | **1.98%** |
| Godot scenes & resources | 256 | Osiris Dense | 395.6 KB | 390.4 KB | **1.31%** |
| Godot scenes & resources | 256 | Ra Dense | 347.9 KB | 332.5 KB | **4.43%** |

## Run the baselines on your own assets

```
pip install lz4 zstandard
python3 baseline.py path/to/your/assets results.csv
```

The script uses Python bindings (one pass to compress, best of three to decompress, exact-restore check); the recorded native SDK run uses seven alternating warmed decode passes, so compare stored sizes directly, not absolute speed from these different loops and writes one row per file and codec. Send the CSV with an evaluation request at https://r8err.com/licensing and we return the Q8 and DN8 rows for the same files.
