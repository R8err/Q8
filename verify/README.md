# Verify the Q8 results yourself

Run the open baselines on the same real game assets, then compare with Q8.

```
pip install lz4 zstandard
python3 run-pack.py bistro      # or: ktx, sponza
```

The script fetches each file from its original public source, checks its SHA-256, measures LZ4, Zstandard 3, Zstandard 19 and zlib 6 (one thread, in memory, exact-restore check) and writes `q8-verify-<pack>.csv`.

Load that file at **https://r8err.com/verify** to see your numbers beside Q8 on the same bytes and download a report.

| Pack | Files | Size | Source | Best recorded Q8 result |
|---|---:|---:|---|---|
| `ktx` KTX & HDR texture samples | 16 | 31.72 MB | [Khronos KTX-Software test images](https://github.com/KhronosGroup/KTX-Software) | Osiris Tuned: **1.03%** smaller than Zstd-3 |
| `bistro` Bistro textures | 34 | 145.41 MB | [Amazon Lumberyard Bistro, Open Research Content Archive (ORCA)](https://developer.nvidia.com/orca/amazon-lumberyard-bistro) | Osiris Tuned: **12.90%** smaller than Zstd-3 |
| `sponza` Sponza scene | 6 | 14.43 MB | [Crytek Sponza, Khronos glTF Sample Assets](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/Sponza) | Osiris Dense: **16.62%** smaller than Zstd-3 |

Recorded Q8 sizes for every preset are in [q8-recorded-results.csv](q8-recorded-results.csv). The files belong to their authors and are not redistributed here; licences are noted in `packs.json`.

This folder contains no Q8 code. To run Q8 on these packs or on your own build, request the evaluation SDK at https://r8err.com/licensing.

## Share your run

Open an issue in this repository and attach your `q8-verify-<pack>.csv`, or the report downloaded from the Verify page, with your CPU and operating system.
