# Progress — JJBA-ASB-recomp

Native PC static recompilation of *JoJo's Bizarre Adventure: All-Star Battle*
(PS3, 2013, `[BLUS31405]`, CyberConnect2 / Bandai Namco) via
[ps3recomp](https://github.com/sp00nznet/ps3recomp).
Last updated: 2026-11-29.

## Milestones

| Subsystem | State | Evidence |
|---|---|---|
| Toolchain / environment | ✅ done | VS2022 BuildTools + clang-cl 19.1.5 **x64**, CMake+Ninja, DevShell `-Arch amd64`; MinGW purged from PATH |
| Decrypted ELF | ✅ done | RPCS3 dump; entry OPD `0xF45F40` → code `0x10240`, module TOC `0xFE3210`; 76,380 OPD descriptors; 431 imports / 27 libs |
| PPU lift | ✅ done | 58,022 functions (50,818 + 7,204 tail wrappers), 44 C++ chunks, ~26M lines C++20 |
| HLE NID table | ✅ done | generated at CMake configure (`ppu_hle_nids.cpp`) |
| Native x64 build | ✅ done | `jjba_recomp.exe` ~403 MB (Debug) + ~210 MB PDB; `/bigobj`; `-j 2` |
| CRT / TLS / entry dispatch | ✅ done | `sys_initialize_tls`, argv setup, entry OPD dispatch |
| Guest heap | 🟡 provisional | bump allocator in `func_00B295C8`, 16-byte aligned, base `0x40000000` |
| Global ctors / TOC correctness | 🔧 **in progress** | see Open blocker |
| `main()` / engine init | ⬜ not reached | — |
| VFS / CPK / CRI file I/O | ⬜ not reached | — |
| RSX → D3D12 | 🟡 backend alive, unexercised | device + 1280x720 D24S8 depth + pipeline states created (run_log2) |
| Audio / SPU / input / save | ⬜ not reached | — |

## Verified TOC domain map (OPD probe)

| TOC | Owners |
|---|---|
| `0x00FE3210` | CRT / entry: `0x10240`, `0x10200`, `0x105D4` |
| `0x01003200` | ctor runner: `0x85B280`, `0xB1FBD0`, and the entire `B3xxxx`/`B4xxxx` cluster |
| `0x00FF320C` | third domain seen by lifter; role TBD |

Ctor table: slot `[0x1003200 - 0x7F9C]` = end `0xED17B4`; last descriptor
`0xFDAF90` (inside OPD window `0xF45F30..0xFDB210`). Only `0x1003200` yields a
sane table; `0xFE3210` yields string bytes (`0x756C7400` = "ult\0").

## Patch register (re-apply via `patches/lock_toc.py` after every lift)

| ID | File / function | Change |
|---|---|---|
| P1 | `ppu_recomp_005.cpp` / `func_00B295C8` | early-return bump allocator (size in r3, ptr out r3, `cia=lr`) |
| P2 | `ppu_recomp_004.cpp` / `func_0085B280` entry | `r2 = 0x01003200` (own OPD toc) |
| P3 | `patches/lock_toc.py` | Entry TOC locks for the `B3xxxx`/`B4xxxx` cluster and `0x00A3BEC4` |

## Open blocker (run_log7)

Ctor bodies execute with `r2 = 0x01415664` (BSS ⇒ TOC-relative loads read 0) →
NULL-page writes/reads, NULL indirect calls, `std::string` "string too long",
`sys_process_exit(1)` at lr `0x00B297E4`. 

**P4b probe results:**
- Ctor table is **sane**: all 6 sampled descriptors carry `toc=0x01003200`.
- **0 sentinel rewrites** found in the entire loaded image (word `0x01415664` does not exist in the ELF file or generated C++).
- Conclusion: garbage `r2` is computed at runtime inside lifted ctor bodies or via a stack restore, not from a bad descriptor.

**Current mitigation:** `patches/lock_toc.py` applies entry TOC locks to force `r2` to the correct OPD TOC at function entry. The function `0x00A3BEC4` (observed doing the first null-write in run_log7) must be added to the script's `targets` list.

## Run-log index

| Log | Config | Outcome |
|---|---|---|
| run_log.txt | P2=`0xFE3210`, exit-lock | wrong ctor table direction; NULL cascade |
| run_log2.txt | P2=`0xFE3210` + unconditional override | table walks string/ELF bytes (`0x7F454C46`, "Defa") |
| run_log3.txt | P2=`0x1003200`, descriptor read intact | sane table; bodies r2=`0x01415664` |
| run_log4.txt | + guarded P3 | unchanged vs log3 |
| run_log5.txt | + P4 (OPD scan) | rewrote 0 sentinels |
| run_log6.txt | + P4b (image-wide scan + chain trace) | rewrote 0 sentinels; chain confirmed sane |
| run_log7.txt | + lock_toc.py (partial targets) | unchanged; `0x00A3BEC4` missing from targets |

## Reproduce

```powershell
# Developer PowerShell for VS 2022 (amd64)
python patches\lock_toc.py
cmake -B build -G Ninja -DPS3RECOMP_DIR=<path>/ps3recomp `
  -DCMAKE_C_COMPILER=clang-cl -DCMAKE_CXX_COMPILER=clang-cl
cmake --build build -j 2
$env:PS3_STDIO_UNBUFFERED="1"
.\build\jjba_recomp.exe game\EBOOT.elf 2>&1 | Tee-Object run_log.txt
```

## Legal

No Sony/Bandai Namco code, keys, assets or binaries are committed. Users supply
their own dump. Unofficial, unaffiliated preservation/interop research.

---
