"""Merge independent packing bounds with compatible retained solver bounds."""
import json
from pathlib import Path
p=Path(__file__).resolve().parent
rows=json.loads((p/'ROWS.json').read_text())
packing={(x['id'],x['trial']):x['count'] for x in json.loads((p/'PACKINGS.json').read_text())}
for r in rows:
    n=packing[r['id'],r['trial']]
    r['own_packing_lower']=n
    r['lower']=max(r['lower'],n)
    assert r['lower']<=r['upper']
(p/'ROWS.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
