"""Verify every global erasure lower bound with a backward route traversal."""
import json
import sys
from time import monotonic
from erasure import OUT, TEXT, run, tiny, windows, panels, verify, encode

start=monotonic()
rows=list(windows(panels()))
if len(sys.argv)>1:
    mode,minimum=map(int,sys.argv[1:])
    better,leaves,candidates=run(TEXT,mode,[w for n,s,w in rows],'bound',minimum)
    assert not better and leaves==206253075
    row=dict(mode=mode,minimum=minimum,better=better,leaves=leaves,candidates=candidates,
             seconds=monotonic()-start)
    print(row,flush=True)
    (OUT/f'lower{mode}.json').write_text(json.dumps(row,indent=2)+'\n')
else:
    print('tiny',tiny(True))
    results=json.loads((OUT/'damage.json').read_text())
    for m,d in enumerate(results['free']):
        path=tuple(map(int,d['path']))
        j=d['index']
        assert list(rows[j][:2])==d['site']
        lost=verify(encode(TEXT,path,m),rows[j][2])
        row=json.loads((OUT/f'lower{m}.json').read_text())
        assert len(lost)==d['minimum']==row['minimum']
        assert row['mode']==m and row['leaves']==d['routes'] and row['better']==0
    print('verified',monotonic()-start)
