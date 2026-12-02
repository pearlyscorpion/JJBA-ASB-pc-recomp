import re, glob, subprocess, sys, pathlib
LIFTER = pathlib.Path("../ps3recomp/tools/spu_lifter.py")
for d in sorted(glob.glob("build/generated_spu/spu_*")):
    d = pathlib.Path(d)
    if not d.is_dir(): continue
    c = (d / "spu_recomp.c").read_text(errors="replace")
    addrs = [int(m, 16) for m in re.findall(r'spu_unsupported\(0x([0-9A-Fa-f]+)', c)]
    if not addrs:
        print(d.name[:20], "already clean"); continue
    lo, hi = min(addrs), max(addrs)
    code_end = lo & ~0xF
    print(f"== {d.name[:20]} unsupported={len(addrs)} min={lo:#x} max={hi:#x} -> code_end={code_end:#x}")
    out = pathlib.Path("build/relift") / d.name
    out.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, str(LIFTER),
                        "--auto-functions", str(d / "image.elf"),
                        "--code-end", hex(code_end),
                        "--output", str(out),
                        "--symbol-prefix", d.name[:12] + "_",
                        "--report", str(out / "report.json")],
                       capture_output=True, text=True)
    tail = (r.stdout or "")[-300:] + (r.stderr or "")[-300:]
    print(tail.strip() or "(no output)")