import pathlib, re, sys
root = pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "recompiled")
# (file, old, new) triples — keep these in sync with your manual edits
EDITS = [
  # ("ppu_recomp_004.cpp", "<exact old line>", "<exact new line>"),
]
for fn, old, new in EDITS:
    p = root/fn; s = p.read_text(encoding="utf-8")
    if old not in s: print(f"SKIP (already applied or moved): {fn}"); continue
    p.write_text(s.replace(old, new, 1), encoding="utf-8"); print(f"patched {fn}")