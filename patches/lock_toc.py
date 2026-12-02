import struct, pathlib, re
elf = pathlib.Path("game/EBOOT.elf").read_bytes()
phoff, = struct.unpack_from(">Q", elf, 0x20)
phentsize, phnum = struct.unpack_from(">HH", elf, 0x36)
segs = []
for i in range(phnum):
    t, fl = struct.unpack_from(">II", elf, phoff+i*phentsize)
    off, va, _, fsz, msz, al = struct.unpack_from(">QQQQQQ", elf, phoff+i*phentsize+8)
    if t == 1: segs.append((va, fsz, off))
def off(v):
    for va, fsz, o in segs:
        if va <= v < va+fsz: return o+(v-va)
o = off(0xF45F30); toc = {}
for i in range(0x952E0//8):
    c, t = struct.unpack_from(">II", elf, o+i*8)
    if t: toc.setdefault(c, t)
# non-OPD split/wrapper functions observed doing NULL traffic; same cluster domain
FALLBACK = {0xA3BEC4: 0x1003200, 0x9FFBC0: 0x1003200,
            0xA00290: 0x1003200, 0xA148D4: 0x1003200}
toc.update({a: t for a, t in FALLBACK.items() if a not in toc})
pat = re.compile(r"(void func_([0-9A-Fa-f]{8})\(ppu_context\* ctx\) \{\n)")
total = 0
for p in sorted(pathlib.Path("recompiled").glob("ppu_recomp_*.cpp")):
    s = p.read_text(encoding="utf-8", errors="replace"); n = 0
    def repl(m):
        global n
        t = toc.get(int(m.group(2), 16))
        if t is None: return m.group(1)
        lock = f"        ctx->gpr[2] = 0x{t:08X}ULL; /* entry TOC lock */\n"
        if s[m.end(1):m.end(1)+len(lock)] == lock: return m.group(1)
        n += 1
        return m.group(1)+lock
    s2 = pat.sub(repl, s)
    if n: p.write_text(s2, encoding="utf-8")
    print(f"{p.name}: locked {n}"); total += n
print("TOTAL locked:", total)