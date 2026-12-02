import subprocess, sys, pathlib
here = pathlib.Path(__file__).resolve().parent
for name in ("patch_malloc.py", "lock_toc.py", "save_r2_direct.py", "patch_free.py"):
    print("==", name)
    subprocess.run([sys.executable, str(here / name)], check=True)