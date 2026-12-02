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
| main() / engine init | 🟡 reached | cellPad/cellKb/cellMouse/cellGcmSys/cellSysmodule/cellSysutil (log14) |
| RSX window / frame clock | 🟡 alive | 1280x720, clear color, draws:0 |
| VFS / CPK / CRI I/O | ⬜ | not reached |
| SPU / SPURS | 🔧 **open blocker** | repeating [cellSpurs] Event; no SPU lifted |
| Audio / input gameplay / save | ⬜ | HLE present, unexercised |

## TOC domain map (OPD-verified)
0x00FE3210 = CRT/entry; 0x01003200 = ctor + B3xxxx/B4xxxx cluster; 0x00FF320C = third domain.
Linker thunk func_00B4C5C0 adds 0x1FFF0 (0xFE3210→0x1003200), independently confirming the map.

## Patch register (run `python patches/apply_patches.py` after every lift)
| ID | Script | Effect |
|---|---|---|
| P1 | patch_malloc.py | bump allocator in func_00B295C8 |
| P2+P3 | lock_toc.py | per-function entry r2 = own OPD TOC |
| P4 | save_r2_direct.py | save/restore r2 around all 244k direct calls (PPC64 thunk semantics) |
| P5 | patch_free.py | free() no-op for bump range [0x40000000,0x80000000) |

## Open blocker (log14)
Engine init completes; window alive; draws:0; repeating [cellSpurs] Event.
Hypothesis: SPURS tasks never run (no SPU lifted) → event flags never posted → main loop waits.
Next: configure with `-DPORT_SPU_INPUTS=game/EBOOT.elf`; inspect SPU_INTERP_STATS / SPU_DUMP_MISS.

## Run-log index (raw logs gitignored; excerpts in docs/evidence.md)
| Log | Config | Outcome |
|---|---|---|
| 1–11 | pre-P4 | NULL cascade / stale-exe traps |
| 12 | P4 linked | NULL cascade gone; real vtable targets |
| 13 | +trace | 1107 ctor dispatches; single abort |
| 14 | +P5 | ctors complete; engine init; window alive; draws:0 |

## Legal
No Sony/Bandai Namco code, keys, assets or binaries committed. Users supply their own dump.