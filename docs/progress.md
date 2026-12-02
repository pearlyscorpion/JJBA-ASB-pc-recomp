```markdown
# Progress — JJBA-ASB-recomp
Last updated: 2026-12-03

## Milestones
| Subsystem | State | Evidence |
|---|---|---|
| Toolchain / native x64 build | ✅ | clang-cl 19.1.5 amd64, CMake+Ninja, ~412 MB exe |
| PPU lift (58,022 funcs / 44 chunks) | ✅ | ~26M lines C++20 |
| CRT / TLS / entry dispatch | ✅ | sys_initialize_tls, entry OPD 0xF45F40 |
| Guest heap | 🟡 provisional | P1 bump malloc + P5 free no-op (leaks by design) |
| Global ctors / TOC correctness | ✅ | 1107 clean dispatches (log13); abort fixed by P5 (log14) |
| main() / engine init | 🟡 reached | cellPad/cellKb/cellMouse/cellGcmSys/cellSysmodule/cellSysutil |
| RSX window / frame clock | 🟡 alive | 1280x720, clear color, draws:0 |
| VFS / CPK / CRI I/O | ⬜ | not reached |
| SPU lift & registration | ✅ | 2 ELFs lifted (data-tail fix), registered via spu_workloads.c |
| SPU / SPURS execution | 🔧 **open blocker** | Kernel chain malformed; EventFlagWait stalls; see log21 |
| Audio / input gameplay / save | ⬜ | HLE present, unexercised |

## TOC domain map (OPD-verified)
- `0x00FE3210` = CRT/entry
- `0x01003200` = ctor + B3xxxx/B4xxxx cluster
- `0x00FF320C` = third domain
Linker thunk `func_00B4C5C0` adds `0x1FFF0` (`0xFE3210`→`0x1003200`), independently confirming the map.

## Patch register (run `python patches/apply_patches.py` after every lift)
| ID | Script | Effect |
|---|---|---|
| P1 | `patch_malloc.py` | Bump allocator in `func_00B295C8` (heap global never initialized by game) |
| P2+P3 | `lock_toc.py` | Per-function entry `r2` = own OPD TOC for ~49k functions |
| P4 | `save_r2_direct.py` | Save/restore `r2` around all 244k direct calls (PPC64 thunk semantics) |
| P5 | `patch_free.py` | `free()` no-op for bump range `[0x40000000, 0x80000000)` to prevent allocator mismatch aborts |

## SPU Data-Tail Fix
The two embedded SPU ELFs (`spu_f76c...` and `spu_dfba...`) contain appended CRI Middleware banners (`"\nCRI/PS3 SPU Ver."`) and lookup tables in their `.text` sections. The auto-lifter misinterprets these as unsupported instructions. 
**Fix:** Use `--code-end` in `spu_lifter.py` to cap the executable range just below the data tail (e.g., `0x23F80` and `0x16390`).

## Open blocker (log21)
Engine init completes; D3D12 window opens. The game creates a SPURS instance (`"NuccSpurs"`, 6 SPUs) and a job chain (`"NuccSpursJobChain"`). 
However, the runtime's SPURS kernel chain (`jc=0x11110180`) walks 4096 commands that are uninitialized self-pointers (`0x11110883`, `0x1111088B`, etc.). 
The PPU thread parks on `EventFlagWait flagEA=0x11110400 pattern=0x0002`.

**A/B Test (`SPURS_EF_FORCE=1`):**
Faking the event flag wake allows execution to continue, but an SPU instance starts at **LS pc `0x2F00`** and immediately null-reads its own Local Store control words (`0x14`, `0x20`, `0x2C`), indicating the STC (SPU Task Control) block was never populated by the PPU/kernel. No jobs are scheduled, and the game eventually halts.

**Hypothesis:** The ps3recomp SPURS kernel implementation is missing a bring-up step or LS initialization sequence specific to this title's `cellSpursInitialize2` parameters or job chain layout.

## Run-log index (raw logs gitignored; excerpts in docs/evidence.md)
| Log | Config | Outcome |
|---|---|---|
| 1–11 | pre-P4 | NULL cascade / stale-exe traps |
| 12 | P4 linked | NULL cascade gone; real vtable targets |
| 13 | +trace | 1107 ctor dispatches; single abort |
| 14 | +P5 | ctors complete; engine init; window alive; draws:0 |
| 15–17 | SPU integration | Configured SPU_DIR; built and linked SPU workloads |
| 18–20 | SPURS stall | Kernel chain malformed; EventFlagWait blocks indefinitely |
| 21 | +SPURS_EF_FORCE | Faked wake; SPU runs at LS 0x2F00 against zeroed STC; no jobs scheduled |

## Legal
No Sony/Bandai Namco code, keys, assets or binaries committed. Users supply their own dump.