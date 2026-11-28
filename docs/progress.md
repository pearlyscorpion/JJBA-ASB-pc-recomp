# Progress — JJBA-ASB-recomp

Native PC static recompilation of *JoJo's Bizarre Adventure: All-Star Battle*
(PS3, `[BLUS31405]`, 2013) via [ps3recomp](https://github.com/sp00nznet/ps3recomp).

**Status: boots through CRT into global constructors; engine `main()` not yet reached.**

## Milestones

| Subsystem | State | Notes |
|---|---|---|
| Toolchain / environment | ✅ 100% | VS2022 BuildTools + clang-cl 19 (amd64 DevShell), CMake+Ninja, MinGW removed from PATH |
| ELF decrypt + analysis | ✅ 100% | RPCS3-dumped `EBOOT.elf`; 76,380 OPDs, 48,978 OPD funcs, 431 imports / 27 libs |
| PPU lift | ✅ 100% | 58,022 functions → 44 C++ chunks (~26M lines), 7,204 tail-entry wrappers |
| Native x64 build | ✅ 100% | `[212/213] Linking jjba_recomp.exe` (~403 MB, Debug + PDB) |
| CRT / TLS / entry dispatch | ✅ 100% | `sys_initialize_tls` OK, entry OPD `0xF45F40` → code `0x10240` |
| Guest heap | ✅ provisional | 16-byte-aligned bump allocator @ `0x40000000` replaces broken Sony malloc (`func_00B295C8`) |
| Global ctor TOC correctness | 🔧 in progress | see "TOC domains" below |
| `main()` / engine init | ⬜ 0% | blocked on ctor completion |
| VFS / CPK / CRI file I/O | ⬜ 0% | junction dump into VFS once `cellFs` paths appear |
| RSX → D3D12 | ⬜ ~5% | device + 1280x720 D24S8 depth + pipeline states already created by SDK backend |
| Audio / ATRAC / SPU | ⬜ ~5% | SDK HLE present; SPU lift not yet run |
| Input / save / trophies | ⬜ ~10% | SDK HLE present, unexercised |

Overall toward a playable port: **~15–20%**.

## Log

- **2026-11-28** — First successful native link after fixing: x86-vs-x64 DevShell
  (`_BitScanReverse64`), MinGW PATH hijack, `mainCRTStartup` (x64 CRT libs),
  `/bigobj`, `-j 2` RAM limit, AV exclusion.
- **2026-11-29** — TOC investigation. Binary has **three TOC domains**:
  `0xFE3210` (CRT/entry), `0xFF320C`, `0x1003200` (ctor runner `0x85B280`, `0xB1FBD0`).
  OPD scan + ctor-slot probe (`probe_toc.py`) proved `func_0085B280` must enter
  with `r2 = 0x1003200` (slot `0xED17B4`, last descriptor `0xFDAF90` ∈ OPD).
  Forcing `0xFE3210` there made the loop walk string/ELF bytes (`0x7F454C46`,
  `"Defa"`, `"ult\0"`). FIX A set to `0x1003200`; table now sane.
- **Open blocker:** ctor *bodies* still receive `r2 = 0x01415664` (a BSS sentinel
  stored in descriptor word1) → NULL-object writes → `std::string` "string too
  long" → `sys_process_exit(1)`. Guarded descriptor-TOC override in the ctor loop
  is being widened from exact-match to a **whitelist of known TOCs**.

## Technical notes

- **TOC domains:** never force the module TOC globally; each function needs its
  own OPD toc. Look it up by scanning the OPD region (`0xF45F30`, size `0x952E0`,
  8-byte BE `{code,toc}` pairs) — `out/EBOOT.functions.json` misses
  boundary-split functions like `0x85B280`.
- **Ctor loop (`func_0085B280`):** entry lock `r2=0x1003200`; per-iteration
  descriptor-TOC load guarded (accept only `0xFE3210/0xFF320C/0x1003200`,
  else fall back to `0xFE3210`); no exit lock (caller restores r2 from stack).
- **Heap:** bump allocator in `func_00B295C8`, early `blr` via `ctx->cia = ctx->lr`.
- **Build env:** Developer PowerShell **amd64** only; `clang-cl` (never `cl`,
  never MinGW clang); `/bigobj`; `-j 2`; exclude `build/`+`recompiled/` from AV.

## Reproduce

```powershell
# lift (then re-apply patches/)
python ..\ps3recomp\tools\ppu_loader.py game\EBOOT.elf -o out/
python ..\ps3recomp\tools\ppu_lifter.py game\EBOOT.elf --functions out/EBOOT.functions.json --hle-stubs out/EBOOT.imports.json -o recompiled/
python patches/apply_patches.py recompiled
# build (amd64 DevShell)
cmake -B build -G Ninja -DPS3RECOMP_DIR=../ps3recomp -DCMAKE_C_COMPILER=clang-cl -DCMAKE_CXX_COMPILER=clang-cl
cmake --build build -j 2
# run
$env:PS3_STDIO_UNBUFFERED="1"; .\build\jjba_recomp.exe game\EBOOT.elf 2>&1 | Tee-Object run_log.txt
