import struct, pathlib, sys
e = pathlib.Path("game/EBOOT.elf").read_bytes()
ph, = struct.unpack_from(">Q", e, 0x20)
esz, num = struct.unpack_from(">HH", e, 0x36)
segs = []
for i in range(num):
    t, f = struct.unpack_from(">II", e, ph + i*esz)
    o, va, _, fsz, msz, al = struct.unpack_from(">QQQQQQ", e, ph + i*esz + 8)
    if t == 1: segs.append((va, fsz, o))
a = int(sys.argv[1], 16)
for v, f, o in segs:
    if v <= a < v + f:
        b = e[o+a-v : o+a-v+64]
        print(hex(a), b.hex())
        print("as C string:", repr(b.split(b"\x00")[0]))
        break
else:
    print(hex(a), "NOT file-backed (BSS → reads as zeros)")