import itertools as it,json
from pathlib import Path
P=Path(__file__).parent;G=P/'generated';ts=json.loads((P/'TAPES.json').read_text()); tables={}
for key,r in ts.items():
 n=len(r['tapes'][0]);ops=[]
 for t in r['tapes']+[list(range(n))]:
  table=[(t[i]+1)%n for i in range(n)];ops.append(table)
 tables[key]={'bank':r['bank'],'pull_tables':ops,'tapes':r['tapes']}
(G/'physical_tables.json').write_text(json.dumps(tables,sort_keys=True))
for d in (0,2,3):
 contexts=list(it.product((-1,0,1),repeat=d));prefixes=[p for l in range(3) for p in it.product((0,1),repeat=l)]
 A=[[q,h,w] for q in contexts for h in contexts for w in it.product((0,1),repeat=d+3)]
 B=[[p,q,w] for p in prefixes for q in prefixes for l in range(d+1,9) for w in it.product((0,1),repeat=l)]
 (G/f'paths{d}.json').write_text(json.dumps({'A':A,'B':B},separators=(',',':')))
 print(d,len(A),len(B))
