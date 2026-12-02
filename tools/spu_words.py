import json, glob, os
for f in sorted(glob.glob('build/generated_spu/*/lift.json')):
    d = json.load(open(f))
    print('==', os.path.basename(os.path.dirname(f))[:24])
    for k, v in d.items():
        if isinstance(v, list):
            print(f'  {k}: list[{len(v)}] sample={v[:8]}')
        elif isinstance(v, dict):
            print(f'  {k}: {json.dumps(v)[:400]}')
        else:
            print(f'  {k}: {str(v)[:200]}')