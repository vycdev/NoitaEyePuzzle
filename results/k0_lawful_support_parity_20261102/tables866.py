"""Rebuild descriptive and verdict tables from rows; no ciphertext input."""
from common866 import *
from decision866 import *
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
def render_tables(z):
 lines=['Verdict: '+z['result']['label'],'Selected cell: '+z['result'].get('primitives',{}).get('K','unavailable'),'','|Cell|n|S2|bins1–5|E8|Omega|placement|CMm5|LATE5|','|---|---:|---:|---|---:|---:|---:|---:|---:|']
 for a,g in z['groups'].items():
  if a.endswith('/all'):
   sc=g['scalar'];lines.append('|'+a[:-4]+'|'+str(g['n'])+'|'+str(sc['S2']['median'])+'|'+str([x['median'] for x in g['raw_bins']])+'|'+str(sc['E8']['median'])+'|'+str(sc['Omega']['median'])+'|'+str(g['Omega_two_sided'])+'|'+str(g['events']['CMm5']['k'])+'|'+str(g['events']['LATE5']['k'])+'|')
 return '\n'.join(lines)+'\n'
def build(stage,rs=None,writeout=True,powered=True):
 rs=rows(stage) if rs is None else rs;counts=expected(stage);plans=read(D/'PLANS.json');validate(rs,counts,stage,plans);eye=targets()
 z=dict(stage=stage,counts=counts,eye=eye,groups={},comparisons={})
 for a in counts:
  for lang in ['all','en','fi']:
   rr=[r for r in rs if r['id']==a and(lang=='all' or r['language']==lang)]
   if rr:z['groups'][a+'/'+lang]=summary(rr,eye)
 for a in NULL_PARENTS:
  for b in [a.replace('K0P','K0'),a+'_NULL','I_ARC']:
   if a not in counts or b not in counts:continue
   for lang in ['all','en','fi']:
    p={e:paired(rs,a,b,e,lang) for e in EVENTS}
    for q in p.values():q.update(p_exact_decimal=exact_decimal(q['wins'],q['losses']),p_reverse_exact_decimal=exact_decimal(q['losses'],q['wins']))
    z['comparisons'][a+':'+b+'/'+lang]=p
 z['result']=dict(label='REPORT_ONLY',main_label_weight=0) if stage=='report' else finalizer(rs,counts,stage,plans,powered=powered)
 if writeout:
  path=G/'tables'/(stage+'.json');write(path,z);(G/'tables'/(stage+'.md')).write_text(render_tables(z))
  write(D/(stage.upper()+'_TABLES.json'),dict(path=str(path.relative_to(ROOT)),sha256=filehash(path),bytes=path.stat().st_size,counts=counts,result=z['result']))
  write(D/(stage.upper()+'_COMPACT.json'),dict(counts=counts,result=z['result'],groups={a:dict(n=g['n'],medians={f:v['median'] for f,v in g['scalar'].items()},bins=[v['median'] for v in g['raw_bins']],events=g['events'],Omega_two_sided=g['Omega_two_sided'],corner_Omega_two_sided=g['CMm5_corners']['Omega_two_sided'],corner_histograms=g['CMm5_corners']['whole_histogram_counts'],corner_Eye_midrank=g['CMm5_corners']['Eye_midrank']) for a,g in z['groups'].items() if a.endswith('/all')}))
  write(D/(stage.upper()+'_PAIRED.json'),z['comparisons'])
 return z
if __name__=='__main__':build(sys.argv[1])
