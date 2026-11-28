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
    c, t = struct.unpack_from(">II", elf, o+i*8); toc.setdefault(c, t)
targets = [0xB46A5C,0xB3CAF0,0xB35DC0,0xB36270,0xB37274,
           0xB38EBC,0xB3938C,0xB38238,0xB38E4C,0xB1FAD8,0xB1A250,0xD93B90,0x00A3BEC4]
files = sorted(pathlib.Path("recompiled").glob("ppu_recomp_*.cpp"))
for a in targets:
    t = toc.get(a)
    if t is None: print(f"{a:#x}: no OPD descriptor, skip"); continue
    name = f"func_{a:08X}"
    lock = f"        ctx->gpr[2] = 0x{t:08X}ULL; /* entry TOC lock */\n"
    pat = re.compile(r"(void "+name+r"\(ppu_context\* ctx\) \{\n)")
    for p in files:
        s = p.read_text(encoding="utf-8", errors="replace")
        if name not in s: continue
        if lock in s: print(f"{name}: already locked"); break
        s2, n = pat.subn(lambda m: m.group(1)+lock, s, count=1)
        if n:
            p.write_text(s2, encoding="utf-8")
            print(f"{name}: locked r2={t:#x} in {p.name}"); break
    else:
        print(f"{name}: definition not found")