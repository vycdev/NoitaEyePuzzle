"""Rebuild descriptive and verdict tables from rows; no ciphertext input."""
from common870 import *
from decision870 import *
from collections import Counter
FIELDS=['S2','E8','Omega','R','J','M','largest','n5','passages','extras','closures','closures_m','noncommuting','triangle_agreements','triangle_failures']
EVENTS=['CMm','CMm5','CM5F','LATE4','LATE5']
def rows(stage):return [json.loads(l) for slot in [0,1] for l in(G/stage/f'part{slot}'/'rows.jsonl').open()]
def expected(stage):
 n=8 if stage=='rehearsal' else 256 if stage=='pilot' else read(D/'MAIN_ALLOCATION.json')['n'] if stage=='main' else read(D/'MAIN_ALLOCATION.json')['report_n']
 nn=8 if stage=='rehearsal' else 64 if stage=='pilot' else 1024 if stage=='main' else 0
 arms=REPORT if stage=='report' else PRIMARY+(REPORT if stage=='rehearsal' else [])
 z={a:n for a in arms};z.update({a+'_NULL':nn for a in NULL_PARENTS if a in arms});return z
def desc(v):
 v=[x for x in v if x is not None]
 return dict(n=len(v),mean=float(np.mean(v)),median=float(np.median(v)),min=min(v),max=max(v),central95=np.quantile(v,[.025,.975]).tolist()) if v else dict(n=0,mean=None,median=None,min=None,max=None,central95=None)
def ev(v):
 k=sum(v);n=len(v);return dict(k=k,n=n,rate=k/n if n else None,exact95=interval(k,n))
def targets():
 sites=read(ROOT/'results/eye_return_ties_20261030/SITES.json');rep=read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json');g=read(ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json')['pooled']
 gaps=[g[str(i)] for i in range(2,13)]
 # SITES bins counts are post-fork offsets, already committed; no raw symbols.
 bins=sites['bins'];bins=list(bins.values()) if isinstance(bins,dict) else bins
 graph=rep['passage_only'];hist=graph['class_size_histogram']
 scalar=dict(S2=sum(bins[:4]),E8=sum(bins[:2])/sum(bins[:4]),Omega=sum(gaps[1::2])/sum(gaps),R=graph['positions_constrained'],J=graph['nontrivial_classes'],largest=max(map(int,hist)),n5=hist.get('5',0),passages=rep['passages'])
 # M is reconstructed from the allowed passage positions, with strict overlap.
 passages=read(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages'];gs=defaultdict(list)
 for p in passages:gs[p['i'],p['j'],p['offset']].append((p['start'],p['end']))
 m=0
 for vv in gs.values():
  end=-1
  for a,b in sorted(vv):
   if a>=end:m+=1
   end=max(end,b)
 scalar['M']=m
 return dict(scalar=scalar,bins=bins,gaps=gaps,class_histogram=hist)
def summary(v,eye):
 cc=[r for r in v if r['CMm5']]
 def mids(rr):
  return dict(scalar={f:mid([r[f] for r in rr if r[f] is not None],t) for f,t in eye['scalar'].items()},bins=[mid([r['bins'][j] for r in rr],t) for j,t in enumerate(eye['bins'])],gaps=[mid([r['gap_counts'][j] for r in rr],t) for j,t in enumerate(eye['gaps'])])
 return dict(n=len(v),scalar={f:desc([r[f] for r in v]) for f in FIELDS},raw_bins=[desc([r['bins'][j] for r in v]) for j in range(5)],events={f:ev([r[f] for r in v]) for f in EVENTS},Omega_two_sided=place([r['Omega'] for r in v if r['Omega'] is not None],eye['scalar']['Omega']),gaps_2_12={str(g):desc([r['gap_counts'][g-2] for r in v]) for g in range(2,13)},whole_histogram_counts=dict(Counter(canonical(r['class_histogram']) for r in v)),Eye_midrank=mids(v),CMm5_corners=dict(n=len(cc),whole_histogram_counts=dict(Counter(canonical(r['class_histogram']) for r in cc)),scalar={f:desc([r[f] for r in cc]) for f in FIELDS},Eye_midrank=mids(cc),Omega_two_sided=place([r['Omega'] for r in cc if r['Omega'] is not None],eye['scalar']['Omega']),rows=[{f:r[f] for f in ['trial','language','book','class_histogram','bins','S2','E8','Omega','R','J','M','n5','largest','passages','closures','closures_m','gap_counts','CMm','CMm5','CM5F','LATE4','LATE5']} for r in cc]))
