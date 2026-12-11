"""Static text only. Shell or changed live response is not a contrary transcription."""
import csv
import json
import re
from hashlib import sha256
from pathlib import Path

root=Path('generated/work_W458')
a,b=[list(csv.reader(p.read_text(encoding='utf-8-sig').splitlines()))
     for p in (Path('data/raw/ngraham_trigrams.csv'),root/'reference.txt')]
assert a==b and len(b)==10 and {len(r) for r in b}=={139}
s=(root/'column.txt').read_text()
visible=re.sub(r'(?is)<(script|style|noscript)\b[^>]*>.*?</\1>','',s)
visible=' '.join(re.sub('<[^>]*>',' ',visible).split())
report=dict(grid_equal=a==b,dimensions=[len(b),len(b[0])],raw_128_131=b[5][130:134],
            qq_title=re.search('<title[^>]*>(.*?)</title>',s)[1],
            qq_tab='"id":"BB08J2","name":"思路分享"' in visible,
            qq_longest_base5=max(map(len,re.findall(r'[0-4]+',visible)),default=0))
for name in ['reference.txt','column.txt']:
    data=(root/name).read_bytes()
    report[name]=dict(bytes=len(data),sha256=sha256(data).hexdigest())
print(report)
Path('results/work/W458/tabs.json').write_text(json.dumps(report,indent=1)+'\n')
