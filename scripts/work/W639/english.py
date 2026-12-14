"""Word counts per printed English line, checked against both K readers."""
from prepare639 import D,O,parse
from pathlib import Path
import json,re,hashlib,unicodedata
row=json.loads(Path('data/reference_texts/kalevala_manifest.json').read_text())[1]
assert row['language']=='English'
words=parse(row)
raw=unicodedata.normalize('NFC',Path(row['path']).read_text(encoding='utf-8-sig'))
parts=re.split(r'^RUNE [IVXL]+\. *$',raw,flags=re.M)[1:]
parts[-1]=parts[-1].split('THE END')[0]
parts[23]=parts[23].split('BOOK II')[0]
lines=[]
for run in parts:
    parsed=[re.findall(r'[^\W\d_]+',line.upper()) for line in run.strip().splitlines()[1:]]
    lines.append([line for line in parsed if line])
assert len(words)==len(lines)==50
with (D/'enlines').open('w') as f:
    for source,run in zip(words,lines):
        assert [w for line in run for w in line]==source
        print(len(run),*map(len,run),file=f)
data=(D/'enlines').read_bytes()
meta=dict(sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),lines=sum(map(len,lines)),
          longest=max(sum(map(len,line)) for run in lines for line in run),
          most=max(len(line) for run in lines for line in run))
print(meta)
(O/'enlines.json').write_text(json.dumps(meta,indent=2)+'\n')
