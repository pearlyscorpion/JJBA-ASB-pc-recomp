import re, pathlib, sys, bisect
targets = [int(a, 16) for a in sys.argv[1:]]
pat = re.compile(r'^void func_([0-9A-Fa-f]{8})\(ppu_context\* ctx\) \{', re.M)
funcs = []
for p in sorted(pathlib.Path("recompiled").glob("ppu_recomp_*.cpp")):
    s = p.read_text(encoding="utf-8", errors="replace")
    line, pos = 1, 0
    for m in pat.finditer(s):
        line += s.count("\n", pos, m.start()); pos = m.start()
        funcs.append((int(m.group(1), 16), p.name, line))
funcs.sort()
addrs = [f[0] for f in funcs]
for t in targets:
    i = bisect.bisect_right(addrs, t) - 1
    if i < 0: print(f"{t:#010x}: none"); continue
    a, f, ln = funcs[i]
    print(f"{t:#010x} -> func_{a:08X} + {t-a:#x}   ({f}:{ln})")