import pathlib, sys
SIG = "void func_00B2959C(ppu_context* ctx) {\n"
GUARD = (
    "        /* P5: bump blocks were never registered with the real heap, so\n"
    "         * heap_free() aborts on them. Bump memory is never reclaimed --\n"
    "         * no-op free() for that range ONLY. */\n"
    "        { uint32_t _p = (uint32_t)ctx->gpr[3];\n"
    "          if (_p >= 0x40000000u && _p < 0x80000000u) {\n"
    "              ctx->cia = ctx->lr; return; } }\n"
)
for p in sorted(pathlib.Path("recompiled").glob("ppu_recomp_*.cpp")):
    s = p.read_text(encoding="utf-8", errors="replace")
    if SIG not in s: continue
    if "P5: bump blocks" in s: print(f"{p.name}: already patched"); break
    p.write_text(s.replace(SIG, SIG + GUARD, 1), encoding="utf-8")
    print(f"{p.name}: patched func_00B2959C (free)"); break
else:
    print("func_00B2959C not found"); sys.exit(1)