"""Copy and authenticate the exact synthetic/public closure into this task."""
import pathlib,json,hashlib,shutil
P=pathlib.Path(__file__).resolve().parent;R=P.parents[1]
old=R/'results/forced_repeat_eye_vs_natural_v2_20261030'
freeze=json.loads((old/'INSTRUMENT_FREEZE.json').read_text())
rows=[]
for x in freeze['files']:
    prefix='results/forced_repeat_eye_vs_natural_v2_20261030/generated/mirror/'
    if not x['path'].startswith(prefix):continue
    src=R/x['path'];b=src.read_bytes()
    assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],src
    dst=P/'generated/mirror'/x['path'][len(prefix):]
    dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.exists():assert dst.read_bytes()==b
    else:dst.write_bytes(b)
    rows.append(dict(source=x['path'],destination=str(dst.relative_to(R)),bytes=len(b),sha256=x['sha256']))
q=old/'lf4_tc6.cjs';dst=P/'lf4_tc6.cjs'
if not dst.exists():shutil.copyfile(q,dst)
assert dst.read_bytes()==q.read_bytes()
rows.append(dict(source=str(q.relative_to(R)),destination=str(dst.relative_to(R)),bytes=q.stat().st_size,sha256=hashlib.sha256(q.read_bytes()).hexdigest()))
(P/'INPUT_PINS.json').write_text(json.dumps(rows,sort_keys=True,indent=2)+'\n')
print('PASS pinned public/synthetic files',len(rows))
