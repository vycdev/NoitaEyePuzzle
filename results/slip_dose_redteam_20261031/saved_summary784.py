print('784_SAVED_SUMMARY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common784 import *
from collections import Counter,defaultdict
groups=defaultdict(list)
with (OLD/'main/rows.jsonl').open() as f:
    for line in f:
        r=json.loads(line);groups[r['id']].append(r)
out={}
for k,rs in groups.items():
    corners=[r for r in rs if r['CMm5']]
    out[k]={'n':len(rs),'corners':len(corners),'language':dict(Counter(r['language'] for r in rs)),
      'corner_language':dict(Counter(r['language'] for r in corners)),
      'gap_means':[sum(r['gap_counts'][j] for r in rs)/len(rs) for j in range(11)],
      'gap2_le5':sum(r['gap_counts'][0]<=5 for r in rs),'gap2_min':min(r['gap_counts'][0] for r in rs),
      'example_schema':list(rs[0])}
write(D/'SAVED_ROW_INVENTORY.json',out)
for kind in ['sources','packets']:
    with (OLD/f'main/{kind}.jsonl').open() as f:r=json.loads(next(f))
    write(G/f'schema_{kind}.json',{k:({'type':type(v).__name__,'length':len(v),'head':v[:2] if isinstance(v,list) else list(v)[:30]} if isinstance(v,(dict,list)) else v) for k,v in r.items()})
checkpoint('saved_inventory',rows=sum(map(len,groups.values())))
