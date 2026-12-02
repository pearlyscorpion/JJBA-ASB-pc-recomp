import pathlib, sys
SIG = "void func_00B295C8(ppu_context* ctx) {\n"
BODY = (
    "        /* P1: guest heap never initialised; bump-allocate instead. */\n"
    "        { static uint64_t bump_ptr = 0x40000000;\n"
    "          uint64_t size = ctx->gpr[3];\n"
    "          if (size == 0) size = 16;\n"
    "          uint64_t aligned = (size + 15) & ~15ull;\n"
    "          ctx->gpr[3] = bump_ptr;\n"
    "          bump_ptr += aligned;\n"
    "          ctx->cia = ctx->lr;\n"
    "          return; }\n"
)
for p in sorted(pathlib.Path("recompiled").glob("ppu_recomp_*.cpp")):
    s = p.read_text(encoding="utf-8", errors="replace")
    if SIG not in s: continue
    if "P1: guest heap" in s: print(f"{p.name}: already patched"); break
    p.write_text(s.replace(SIG, SIG + BODY, 1), encoding="utf-8")
    print(f"{p.name}: patched func_00B295C8 (malloc)"); break
else:
    print("func_00B295C8 not found"); sys.exit(1)