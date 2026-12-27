# Q8 developer guide

Q8 is a C/C++ compression SDK for game assets. It has three tiers, each measured against the codec it replaces:

- **Horus (Stream)** - replaces LZ4. Real-time streaming from SSD or network into memory.
- **Osiris (Balanced)** - replaces Zstandard level 3. Asset packages and level loads.
- **Ra (Archive)** - replaces Zstandard level 19. Distribution builds, patches and cold storage.

Each tier has three presets: **Quick** (faster encoding for development and CI builds), **Dense** (the default) and **Tuned** (opt-in asset-specific searches).

## 1. Measured results

56 real game assets, 191.55 MB in total: BC1–BC7 DDS textures, KTX and HDR images, PNG images and Sponza glTF geometry. Linux x86-64, in-memory timing, single thread. Every preset restored 56/56 files exactly, both in-process and through a fresh command-line process.

| Preset | Stored size | vs competitor | Stream decode | vs competitor | Encode |
|---|---|---|---|---|---|
| Horus Quick | 127.93 MB | −0.60% vs LZ4 | 6,346 MB/s | 1.21× | 320.7 MB/s |
| Horus Dense (default) | 125.02 MB | −2.86% vs LZ4 | 8,605 MB/s | 1.59× | 129 MB/s |
| Horus Tuned | 120.69 MB | −6.22% vs LZ4 | 6,035 MB/s | 1.15× | 70.3 MB/s |
| Osiris Quick | 101.51 MB | −7.27% vs Zstd-3 | 2,045 MB/s | 1.41× | 32.4 MB/s |
| Osiris Dense (default) | 99.45 MB | −9.15% vs Zstd-3 | 1,881 MB/s | 1.30× | 18.4 MB/s |
| Osiris Tuned | 98.63 MB | −9.91% vs Zstd-3 | 1,938 MB/s | 1.34× | 6.2 MB/s |
| Ra Quick | 99.53 MB | −0.45% vs Zstd-19 | 1,476 MB/s | 1.24× | 3.9 MB/s |
| Ra Dense (default) | 94.93 MB | −5.06% vs Zstd-19 | 1,629 MB/s | 1.37× | 1.2 MB/s |
| Ra Tuned | 94.93 MB | −5.06% vs Zstd-19 | 1,491 MB/s | 1.35× | 1.1 MB/s |

Competitors on the same files: LZ4 128.70 MB, encode 1138 MB/s, decode 5,416 MB/s. Zstandard 3 109.47 MB, encode 316.6 MB/s, decode 1,449 MB/s. Zstandard 19 99.99 MB, encode 5.9 MB/s, decode 1,193 MB/s.

Stream decode is the trusted-package path (section 3). The fully checked decode path is slower because it recomputes a checksum over every restored byte. Q8 spends build time to win on size and load speed.


## 2. Basic use

Include `q8.h` and link `libq8game.so` (Linux), `libq8game.a` (static) or `q8.dll` (Windows).

```c
#include "q8.h"
#include <stdlib.h>

int pack(const uint8_t *src, size_t size, uint8_t **out, size_t *out_size) {
    q8_config cfg = q8_config_for(Q8_MODE_OSIRIS, Q8_STRENGTH_DENSE);
    size_t capacity = 0, work = 0;
    if (q8_bound(size, cfg, &capacity, &work) != Q8_GAME_OK) return -1;
    uint8_t *dst = malloc(capacity);
    uint8_t *ws = work ? malloc(work) : NULL;
    int rc = q8_compress(src, size, NULL, 0, dst, capacity, ws, work, cfg, out_size);
    free(ws);
    if (rc != Q8_GAME_OK) { free(dst); return rc; }
    *out = dst;
    return 0;
}

int unpack(const uint8_t *frame, size_t size, uint8_t **out) {
    q8_info info;
    if (q8_inspect(frame, size, Q8_GAME_MAX, &info) != Q8_GAME_OK) return -1;
    uint8_t *dst = malloc(info.raw_size);
    uint8_t *ws = info.workspace_size ? malloc(info.workspace_size) : NULL;
    size_t written = 0;
    int rc = q8_decompress(frame, size, dst, info.raw_size, ws,
                           info.workspace_size, Q8_GAME_MAX, &written);
    free(ws);
    if (rc != Q8_GAME_OK) { free(dst); return rc; }
    *out = dst;
    return 0;
}
```

- `q8_config_for(mode, strength)` is the same preset constructor used by the CLI, Node addon and benchmarks.
- `mesh_table` describes geometry sections explicitly (sorted 12-byte entries). Pass `NULL, 0` when you have none; Q8 never guesses strides.
- Largest single input is `Q8_GAME_MAX` (64 MiB). Split larger packages into separate frames.
- Return codes: `Q8_GAME_OK`, `Q8_GAME_ARGUMENT`, `Q8_GAME_CAPACITY`, `Q8_GAME_INVALID`, `Q8_GAME_FAILURE`.

## 3. Stream decode for trusted packages

`q8_decompress` checks the frame checksum and the restored-data checksum. If your engine already verifies the whole package (for example a signed pak file checked on mount), use the stream path, which skips the checksums but keeps all structure, size and overlap checks:

```c
q8_info info;
if (q8_stream_inspect(frame, size, Q8_GAME_MAX, &info) == Q8_GAME_OK)
    q8_stream_decompress(frame, size, dst, info.raw_size,
                         ws, info.workspace_size, Q8_GAME_MAX, &written);
```

Never use the stream path on data that has not been authenticated as a whole.

## 4. Memory manager

Route the SDK's memory through your engine's allocator (arena, TLSF, engine heap). Set it once, before any other Q8 call, and never while calls are running.

```c
static void *eng_alloc(void *opaque, size_t size) { return EngineAlloc(size, 16); }
static void  eng_free(void *opaque, void *p)      { EngineFree(p); }

q8_allocator a = { eng_alloc, eng_free, NULL };
if (q8_set_allocator(&a) != 0) { /* refused, see below */ }
```

What goes through the hook:

- **Linux, Android, ARM64 shared builds** — Zstandard contexts, DN8 dictionaries and the core engine's working memory (through a library-local bridge that never replaces the game's own global `new`/`delete`).
- **Windows `q8.dll`** - the same, including engine working memory.
- **Static builds** - Zstandard contexts and dictionaries go through the hook; the core engine uses the game's own global `operator new`, so it already follows the game's memory manager.
- **Not routed** - the profile registry's small bookkeeping.

Rules:

- Blocks must be at least 16-byte aligned.
- If your allocator returns `NULL`, the call returns `Q8_GAME_FAILURE`. Q8 never switches to a different stored format because memory ran out, so output bytes never depend on allocator success.
- `q8_set_allocator(NULL)` restores the default.

## 5. Threads

When the SDK is built with internal multithreaded encoding (`Q8_THREADS > 1`), `q8_set_allocator` is refused. A refused allocation on one of the SDK's own helper threads cannot be reported back safely and would end the process instead of returning an error.

Recommended pattern: keep Q8 single-threaded and run one Q8 call per job in your engine's own job system (Unreal task graph, Unity job system, fibre pools). Each job gets its own output buffer and workspace. This scales across cores and keeps every out-of-memory case as a normal error.

A `q8_profile_set` may not be loaded and used for decoding at the same time from several threads. Load profiles first, then share the set read-only, or give each thread its own set.

## 6. DN8 profiles

DN8 trains a small shared dictionary for one asset family (shaders, JSON/glTF, configuration files). Measured extra savings on top of normal compression: SPIR-V −18.10%, Godot projects −17.16%, glTF/JSON −11.66%, DXBC −35.26%. Raw GPU textures gain almost nothing, so do not train on them. Small `.bin` files lost 5.43% and were rejected; always compare on held-out files.

Training runs offline in the Node build tool:

```bash
node smart-cli.mjs train BUILD dictionary shaders INPUT_DIR MANIFEST shaders.q8dp --trusted
node smart-cli.mjs pack  BUILD osiris dense INPUT_DIR MANIFEST OUT_DIR shaders.q8dp --trusted
```

Keep training files and test files separate. A profile is stored once per batch, and its size counts against the savings.

At runtime the C SDK loads profiles directly. Node.js is not required:

```c
q8_profile_set *set = NULL;
q8_profiles_create(&set);
q8_profiles_load_file(set, "shaders.q8dp");

char id[65]; int required = 0;
q8_frame_profile_id(frame, size, id, &required);
if (required && !q8_profiles_has(set, id)) { /* load the missing profile */ }

size_t written = 0;
q8_decompress_with_profiles(set, frame, size, dst, capacity, Q8_GAME_MAX, 0, &written);
q8_profiles_destroy(set);
```

Profile identity and the restored data's SHA-256 are always checked.

## 7. Web browsers (WebAssembly)

Two builds are produced from the same engine, and both write byte-identical files to native builds:

- **wasm32 (default)** - runs everywhere, including Safari on iPhone, iPad and Mac.
- **wasm64** - for browsers with Memory64 support that need more than 4 GB of memory.

Measured in-memory decode of one 10 MB file in Node (wasm32, current scalar build): Horus about 6,000 MB/s stream; Osiris about 440 MB/s; Ra about 380 MB/s. Horus beats LZ4 in the same environment on size and decode speed. Osiris and Ra still beat Zstandard on size in the browser, but on decode speed they range from slower to faster depending on the file, because the current web build does not use vector instructions.

Planned: a SIMD128 build. Modern browsers (Chrome, Edge, Firefox, Safari 16.4+) support 128-bit WebAssembly vector instructions, which the engine's existing 128-bit paths can use. This is expected to raise Osiris and Ra decode substantially, but it has not been built or measured yet.

Recommended loader once both builds ship — detect SIMD support and fall back automatically:

```js
const simdProbe = new Uint8Array([0,97,115,109,1,0,0,0,1,5,1,96,0,1,123,3,2,1,0,10,10,1,8,0,65,0,253,15,253,98,11]);
const file = WebAssembly.validate(simdProbe) ? 'q8-simd.wasm' : 'q8-scalar.wasm';
const { instance } = await WebAssembly.instantiateStreaming(fetch(`/wasm/${file}`), imports);
```

## 8. Platforms and how each was verified

| Platform | Build | Verified on | Result |
|---|---|---|---|
| Linux x86-64 | GCC/Clang, shared and static | Real hardware | Full 56-file benchmark, 180,000-input fuzzing with sanitizers, out-of-tree install |
| Windows x86-64 | MinGW-w64 `q8.dll` | Wine | 156/156 frames byte-identical to Linux, restore both ways, 24 profile frames |
| Android ARM64 | NDK/Bionic, 16 KiB pages | Emulation | 63 frames + 24 profile cases; real-device load, speed and memory not yet measured |
| macOS / Apple Silicon | Clang, ARM NEON | ARM64 Linux emulation and Mach-O build only | 72 frames + 24 profile cases; no native Mac testing has been done |
| WebAssembly | Emscripten wasm32/wasm64 | Node 24 | 72 frames + 24 profile cases; not yet timed in a real browser |
| PS5 / Xbox / Switch | Same C interface | Not tested | Plain C interface, x86-64 and ARM64 code tested, caller memory manager; console runs need licensed devkits |

MSVC builds of the Windows DLL have not been tested; the verified Windows build uses MinGW-w64 with `-mno-ms-bitfields`.

## 9. Safety notes

- The SDK is for trusted, authenticated game assets. Checked decode detects corruption, but decoding hostile input is not claimed safe.
- Old Q8G1 and Q8G2 frames still decode. New frames are Q8G3.
- Encoding is deterministic: the same input and preset produce the same bytes on every platform.

## 10. Long-term access to your files

A shipped game must keep loading for as long as people play it. Q8 does not depend on R8err to do that.

- **Fully offline.** The SDK makes no network calls and has no licence server, activation step or expiry date. A library built into your game keeps restoring files exactly as shipped.
- **Decoder source code.** Every licence includes the source code for the decoder. Check it into your own repository so you can audit it and rebuild it for future compilers and platforms without needing anything from us.
- **Older files keep working.** Files written by earlier releases (`Q8G1`, `Q8G2`) restore through the same `q8_decompress` call as current `Q8G3` files.
- **Same bytes everywhere.** The same input and settings produce the same file on every supported platform, so a package built today can be reproduced and checked later.

Recommended practice: store the exact SDK package and decoder source you shipped with alongside your game's source, together with any trained profiles your files need. A file that names a profile cannot be restored without that profile.
