"""Compact hash and size receipt for the reproducible local intermediates."""
from pathlib import Path
import hashlib,json,sys
out=Path('results/work/W525')
tmp=Path('generated/work_W525')
data={}
def entry(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
    data[p.name]=[p.stat().st_size,h.hexdigest()]
for lang in ('EN','FI'):
    for suffix in ('.bin','.txt','Check.json','LL.txt','Logit.txt','Net.bin','Param.txt','Scores.txt','Weights.txt','Direct.bin','DirectParam.txt','DirectLogit.txt'):
        entry(tmp/(lang+suffix))
for name in ['mask.txt','bins.json','primary.bin','pool.txt','mirrored.txt','blocks.txt','identity.bin','identity.txt']:
    entry(tmp/name)
(out/'manifest.json').write_text(json.dumps(dict(python=sys.version.split()[0],regenerate='sh scripts/work/W525/run.sh',files=data),indent=2)+'\n')
sizes=[p.stat().st_size for p in out.iterdir()]
print(len(sizes),max(sizes),sum(sizes))
assert max(sizes)<2**20 and sum(sizes)<5*2**20
