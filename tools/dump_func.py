import re, pathlib, sys
a = sys.argv[1].upper().replace("0X", "").zfill(8)
lim = int(sys.argv[2]) if len(sys.argv) > 2 else 2500
pat = re.compile(r'void func_' + a + r'\(ppu_context\* ctx\) \{\n(.*?)\n\}', re.S)
hit = False
for p in sorted(pathlib.Path("recompiled").glob("ppu_recomp_*.cpp")):
    s = p.read_text(encoding="utf-8", errors="replace")
    m = pat.search(s)
    if m:
        hit = True
        print(f"=== {p.name}:{s[:m.start()].count(chr(10))+1}  func_{a} ===")
        print(m.group(1)[:lim])
if not hit:
    print(f"func_{a}: no definition — likely a mid-function address")