"""Printed word counts for each Finnish line, reusing W581."""
from prepare639 import D,O,parse
from pathlib import Path
import json,sys,hashlib
sys.path.insert(0,'scripts/work/W581')
import inputs as w581
row=json.loads(Path('data/reference_texts/kalevala_manifest.json').read_text())[0]
assert row['language']=='Finnish'
words=parse(row)
lines=w581.read()
assert len(words)==len(lines)==50
with (D/'lines').open('w') as f:
    for source,run in zip(words,lines):
        assert [w for line in run for w in line]==source
        print(len(run),*map(len,run),file=f)
data=(D/'lines').read_bytes()
meta=dict(sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),lines=sum(map(len,lines)))
(O/'lines.json').write_text(json.dumps(meta,indent=2)+'\n')
