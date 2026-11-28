# JJBA-ASB-recomp

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A work-in-progress **native PC static recompilation** of
*JoJo's Bizarre Adventure: All-Star Battle* `[BLUS31405]` (PlayStation 3, 2013,
CyberConnect2 / Bandai Namco), built on the
[ps3recomp](https://github.com/sp00nznet/ps3recomp) toolchain.

The PS3 PowerPC (PPU) executable is lifted to C++ and compiled natively for
Windows x64. This repository contains **only the port scaffold, patches and
docs** — no copyrighted game code, assets, or binaries.

## Status

| Milestone | State |
|---|---|
| PPU lift (58k functions) + native x64 build | ✅ done |
| CRT / TLS / entry dispatch | ✅ done |
| Guest heap (bump allocator) | ✅ provisional |
| Global ctor TOC correctness | 🔧 in progress |
| `main()` / engine init, VFS / CPK I/O | ⬜ not reached |
| RSX → D3D12 graphics, audio / SPU | ⬜ not reached |

## Requirements

- Windows x64, Visual Studio 2022 Build Tools with **C++ Clang Compiler**
- CMake ≥ 3.20, Ninja, Python ≥ 3.10
- A **legally obtained** PS3 dump of the game (you supply `EBOOT.elf` + assets)
- [ps3recomp](https://github.com/sp00nznet/ps3recomp) checked out beside this repo

## Build

Open **Developer PowerShell for VS 2022 (amd64)** — the x64 environment is
required (`_BitScanReverse64`, 4 GB guest arena):

```powershell
cmake -B build -G Ninja `
  -DPS3RECOMP_DIR=<path>/ps3recomp `
  -DCMAKE_C_COMPILER=clang-cl -DCMAKE_CXX_COMPILER=clang-cl
cmake --build build -j 2
```

## Run

```powershell
.\build\jjba_recomp.exe <path>/EBOOT.elf [vfs-root]
```

## Reproducible Patches

Lifted output is generated; hand-fixes live in `patches/apply_patches.py` and
are re-applied after every `ppu_lifter.py` run. See `docs/PROGRESS.md`.

## Legal

This project is for preservation/interop research. It ships **no** Sony or
Bandai Namco code, keys, assets, or binaries. You must provide **your own dump**.
JoJo's Bizarre Adventure and All-Star Battle are trademarks of their
respective owners; this project is unaffiliated and unofficial.


## Tooling & AI disclosure
- **Lifting/recompilation:** [ps3recomp](https://github.com/sp00nznet/ps3recomp)
  (deterministic lifter; no AI in the generated C++).
- **Behavior reference:** RPCS3.
- **AI assistance:** Claude (Anthropic) was used for reverse-engineering
  guidance, build troubleshooting and documentation. Every binary-level claim
  was verified against ELF/OPD evidence and run logs; all patches are
  human-applied and human-tested.
