import json
from pathlib import Path
import numpy as np
from extract40 import extract
from precheck import counter
from physical import verify
P=Path(__file__).parent/'generated/precheck_packets.jsonl'
rows=[json.loads(s) for s in P.read_text().splitlines()]
chars=0
for r in rows:
    chars+=verify(r)
    assert np.allclose(list(extract(r['S']).values()),counter(r['S']),atol=1e-14,rtol=0)
for trial in {q['trial'] for q in rows}:
    a,b=[next(q for q in rows if q['trial']==trial and q['id']==arm) for arm in ('K0','K0-independent')]
    assert a['source_hash']!=b['source_hash'] and a['key_hash']!=b['key_hash']
print(json.dumps(dict(packets=len(rows),characters=chars,independent_counter=True,source_key_distinct_groups=2)))
