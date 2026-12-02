import re, pathlib
pat = re.compile(r'(func_[0-9A-Fa-f]{8}\(ctx\); DRAIN_TRAMPOLINE\(ctx\);)')
total = 0
for p in sorted(pathlib.Path("recompiled").glob("ppu_recomp_*.cpp")):
    s = p.read_text(encoding="utf-8", errors="replace")
    if "_sv2" in s: print(f"{p.name}: already wrapped"); continue
    s2, n = pat.subn(r'{ uint64_t _sv2 = ctx->gpr[2]; \1 ctx->gpr[2] = _sv2; }', s)
    if n: p.write_text(s2, encoding="utf-8")
    print(f"{p.name}: wrapped {n}"); total += n
print("TOTAL:", total)