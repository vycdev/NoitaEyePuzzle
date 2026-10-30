#!/Users/vycdev/eyeloop/venv/bin/python
"""Independent event-record recount and table reconstruction, using block weights."""
import json, math, collections, itertools, sys
import numpy as np
import split702 as s
G=s.G; s.stamp('independent_rebuild_start'); out=G/'independent'; out.mkdir(exist_ok=False)
rows=json.load(open(G/'rows.json')); metadata={(r['block'],r['id']):r for r in rows}; mats={}; slow={}
with (G/'events.jsonl').open() as f:
 for line in f:
  x=json.loads(line); key=x['block'],x['id']; events=x['events']; z=np.zeros((64,2,2),dtype=np.int64)
  # Independent table: group by explicit lag and token class, then count hit flags.
  buckets=collections.defaultdict(list)
  for i,j,k,e,h in events: buckets[k,e].append(h)
  for (k,e),hits in buckets.items(): z[k-1,e]=[len(hits),sum(hits)]
  assert z.tolist()==metadata[key]['v']; mats[key]=z
  if key[0]<16: slow[key]=events
assert len(mats)==3072 and len(slow)==48
# Third recount: scan columns globally then pair combinations, independently derive mismatch and validity.
checked=0
with (s.SRC/'generated/main.jsonl').open() as f:
 for line in f:
  p=json.loads(line); key=p['block'],p['id']
  if key not in slow: continue
  actual=[]
  for i in range(8):
   for j in range(i+1,9):
    n=min(len(p['pt'][i]),len(p['pt'][j])); different=[x for x in range(n) if p['pt'][i][x]!=p['pt'][j][x]]; f0=different[0] if different else n
    if f0==0 or f0==n: continue
    for t in range(f0+1,min(n,f0+65)):
     actual.append([i,j,t-f0,int(p['pt'][i][t]==p['pt'][j][t]),int(p['S'][i][t]==p['S'][j][t])])
  assert actual==slow[key]; checked+=1
assert checked==48
blocks=sorted({k[0] for k in mats}); strata=collections.defaultdict(list)
for ix,b in enumerate(blocks):
 r=metadata[b,'DICE24'];strata[r['language'],r['book']['id']].append(ix)
rng=np.random.default_rng(702662); draws=np.array([np.concatenate([rng.choice(v,len(v),replace=True) for v in strata.values()]) for _ in range(2000)])
def ci(x):
 y=sorted(x); return [float(y[math.ceil(.025*len(y))-1]),float(y[math.ceil(.975*len(y))-1])]
def describe(sub):
 ar=np.stack([mats[r['block'],r['id']] for r in sub]); out={'n':len(sub),'bins':[]}
 for lo,hi in s.BINS:
  x=ar[:,lo:hi].sum(axis=(0,1)); z={}
  for label,i in [('unequal',0),('equal',1)]:
   o,h=map(int,x[i]);z[label]={'opportunities':o,'hits':h,'rate':h/o if o else None}
  out['bins'].append(z)
 for label,col in [('unequal',0),('equal',1),('total',None)]:
  xs=[int((a[:32,:,1] if col is None else a[:32,col,1]).sum()) for a in ar]; ordered=sorted(xs); n=len(xs)
  out[label]={'mean':sum(xs)/n,'median':float(np.median(xs)),'central95_nearest_rank':[ordered[math.ceil(.025*n)-1],ordered[math.ceil(.975*n)-1]]}
 return out
tables={}
for role in s.ROLES:
 rr=[metadata[b,role] for b in blocks]; sections={'all':describe(rr)}
 for field in ('language','book','prototype'):
  partitions=collections.defaultdict(list)
  for r in rr:
   k=r['language'] if field=='language' else str(r['book']['id']) if field=='book' else r['language']+':'+str(r['replica']);partitions[k].append(r)
  sections[field]={k:describe(v) for k,v in sorted(partitions.items())}
 tables[role]=sections
contrasts={}
for a,b in [('DICE24','DP24'),('DICE24','K0'),('DP24','K0')]:
 differences=np.array([mats[t,a][:32,:,1].sum(axis=0)-mats[t,b][:32,:,1].sum(axis=0) for t in blocks]); u,e=map(int,differences.sum(axis=0)); n=len(blocks); boot=differences[draws].sum(axis=1)/n; tot=boot[:,0]+boot[:,1]; nz=tot!=0
 contrasts[a+'-'+b]={'total':(u+e)/n,'unequal':u/n,'equal':e/n,'integer_sums':{'total':u+e,'unequal':u,'equal':e},'intervals':{'total':ci(tot),'unequal':ci(boot[:,0]),'equal':ci(boot[:,1])},'shares':{name:{'point':value/(u+e) if u+e else None,'interval':ci(boot[nz,ix]/tot[nz]) if nz.any() else None,'undefined_draws':int((~nz).sum())} for ix,(name,value) in enumerate([('unequal',u),('equal',e)])}}
ind={'n_blocks':len(blocks),'tables':tables,'contrasts':contrasts,'opportunity_mismatch_blocks':[b for b in blocks if any(not np.array_equal(mats[b,s.ROLES[0]][:,:,0],mats[b,r][:,:,0]) for r in s.ROLES[1:])],'bootstrap':{'draws':2000,'seed':702662,'strata':{str(k):len(v) for k,v in strata.items()},'method':'whole paired blocks, within language/book; nearest-rank ceil(p*n), ties retained'}}
original=json.load(open(G/'report.json')); assert ind==original
s.dump(out/'report.json',ind); (out/'report.md').write_text(s.full_markdown(ind)); assert (out/'report.md').read_bytes()==(G/'report.md').read_bytes()
s.dump(s.P/'REBUILD_RECEIPT.json',{'event_records':len(mats),'independent_event_recount_originals':checked,'canonical_json':'exact','markdown':'byte identical','bootstrap_draw_seed':702662,'route':'event buckets and independently expressed group aggregation; same renderer for final Markdown'})
s.stamp('independent_rebuild_end'); print('rebuild exact; 48 originals independently recounted')
