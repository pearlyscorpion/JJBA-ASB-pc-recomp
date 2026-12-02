# JJBA-ASB-recomp

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A work-in-progress **native PC static recompilation** of
*JoJo's Bizarre Adventure: All-Star Battle* `[BLUS31405]` (PlayStation 3, 2013,
CyberConnect2 / Bandai Namco), built on the
[ps3recomp](https://github.com/sp00nznet/ps3recomp) toolchain.

The PS3 PowerPC (PPU) and SPU executables are lifted to C/C++ and compiled natively for
Windows x64. This repository contains **only the port scaffold, patches and
docs** — no copyrighted game code, assets, or binaries.

## Status

| Milestone | State |
|---|---|
| PPU lift (58k functions) + native x64 build | ✅ done |
| CRT / TLS / entry dispatch | ✅ done |
| Guest heap (bump allocator) | 🟡 provisional |
| Global ctor TOC correctness | ✅ done |
| `main()` / engine init | 🟡 reached |
| RSX → D3D12 window | 🟡 alive (clear color, draws: 0) |
| VFS / CPK / CRI I/O | ⬜ not reached |
| SPU lift & registration | ✅ done (2 ELFs, data-tail fix) |
| SPU / SPURS execution | 🔧 **open blocker** (kernel bring-up) |

## Requirements

- Windows x64, Visual Studio 2022 Build Tools with **C++ Clang Compiler (amd64)**
- CMake ≥ 3.20, Ninja, Python ≥ 3.10
- A **legally obtained** PS3 dump of the game (you supply `EBOOT.elf` + assets)
- [ps3recomp](https://github.com/sp00nznet/ps3recomp) checked out beside this repo

## Build

Open **Developer PowerShell for VS 2022 (amd64)** — the x64 environment is
required (`_BitScanReverse64`, 4 GB guest arena):

```powershell
# 1. Configure and build the PPU
cmake -B build -G Ninja `
  -DPS3RECOMP_DIR=<path>/ps3recomp `
  -DCMAKE_C_COMPILER=clang-cl -DCMAKE_CXX_COMPILER=clang-cl
cmake --build build -j 2

# 2. Apply reproducible patches to the lifted PPU code
python patches\apply_patches.py

# 3. Rebuild to compile the patched PPU
cmake --build build -j 2
```

## SPU Modules

The game uses two embedded SPU ELFs. The auto-lifter chokes on their appended CRI/rodata data tails.
They must be lifted with a manual `--code-end` boundary (see `tools/relift_spu.py` for the exact offsets),
placed in `spu/images/`, and registered via `build_spu_workloads.py` into `spu/spu_workloads.c`.

## Run

```powershell
.\build\jjba_recomp.exe <path>/EBOOT.elf [vfs-root]
```

## Diagnostic Environment Variables

- `SPURS_EF_FORCE=1`: Fakes the SPURS event flag wake (A/B testing only; bypasses the kernel stall).
- `SPU_DUMP_MISS=1`: Dumps unrecognized SPU images loaded at runtime.

## Reproducible Patches

Lifted output is generated; hand-fixes live in `patches/` and are re-applied
after every `ppu_lifter.py` run via `python patches/apply_patches.py`.
See `docs/PROGRESS.md` for the exact patch register.

## Tooling & AI Disclosure

- **Lifting/recompilation**: [ps3recomp](https://github.com/sp00nznet/ps3recomp) (deterministic lifter; no AI in the generated C++).
- **Behavior reference**: RPCS3.
- **AI assistance**: AI (Qwen & Claude) was used for reverse-engineering guidance, build
troubleshooting, and documentation. Every binary-level claim was verified
against ELF/OPD evidence and run logs; all patches are human-applied and human-tested.

## Legal

This project is for preservation/interop research. It ships **no** Sony or
Bandai Namco code, keys, assets, or binaries. You must provide **your own dump**.
JoJo's Bizarre Adventure and All-Star Battle are trademarks of their
respective owners; this project is unaffiliated and unofficial.