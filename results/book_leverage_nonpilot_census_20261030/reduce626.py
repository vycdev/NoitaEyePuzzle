import collections,itertools,random,statistics,math
from instrument626 import weighted
METRICS=['S2','E8','occ1','occ2','occ3','occ4','occ5','passages','extras','offsets','closures','noncommuting','triangles','five','six','corner']
def aggregate(rows,bootstrap=1000):
 if not rows:raise ValueError('empty main population')
 cells=collections.defaultdict(list)
 for r in rows:cells[r['study'],r['family']].append(r)
 out={}
 for (study,family),rr in sorted(cells.items()):
  books=sorted({(r['language'],str(r['book'])) for r in rr}); z={'n':len(rr),'books':{},'metrics':{}}
  for book in books:
   s=[r for r in rr if (r['language'],str(r['book']))==book];z['books'][':'.join(book)]={'n':len(s),'missing_E8':sum(r['E8'] is None for r in s),'closure_UNKNOWN':sum(r['closure_status']=='UNKNOWN' for r in s),'conflict_packets':sum(r['conflicts']>0 for r in s),'metrics':{m:{'mean':statistics.mean(float(r[m]) for r in s if r[m] is not None) if any(r[m] is not None for r in s) else None,'values':sorted(float(r[m]) for r in s if r[m] is not None)} for m in METRICS},'floors':{k:sum(r['hits'][k] for r in s) for k in ('passages','extras','offsets','closures','noncommuting','triangles')}}
  for m in METRICS:
   full=weighted(rr,m);ds={':'.join(b):weighted(rr,m,b) for b in books}; effects={k:full['mean']-v['mean'] if full and v else None for k,v in ds.items()};valid={k:v for k,v in effects.items() if v is not None};maxabs=max(map(abs,valid.values())) if valid else None
   z['metrics'][m]={'allocation_mean':statistics.mean(float(r[m]) for r in rr if r[m] is not None) if any(r[m] is not None for r in rr) else None,'standardized':full,'delete':ds,'effects':effects,'delete_mean_range':[min(v['mean'] for v in ds.values() if v),max(v['mean'] for v in ds.values() if v)] if any(ds.values()) else None,'effect_signs':{k:('positive' if v>1e-12 else 'negative' if v< -1e-12 else 'zero') if v is not None else 'undefined' for k,v in effects.items()},'largest_abs':maxabs,'largest_books':[k for k,v in valid.items() if abs(abs(v)-maxabs)<1e-12] if valid else []}
  out[f'{study}:{family}']=z
 # Pairwise means and deletion signs use same trial blocks, preserving family pairs.
 contrasts={}
 for study in ('570','582'):
  fam=sorted(f for s,f in cells if s==study)
  for a,b in itertools.combinations(fam,2):
   aa={r['trial']:r for r in cells[study,a]};bb={r['trial']:r for r in cells[study,b]};assert aa.keys()==bb.keys();pairs=[]
   for t in sorted(aa):
    x,y=aa[t],bb[t];assert (x['language'],x['book'])==(y['language'],y['book']);q=dict(x)
    for m in METRICS:q[m]=float(x[m])-float(y[m]) if x[m] is not None and y[m] is not None else None
    pairs.append(q)
   books=sorted({(r['language'],str(r['book'])) for r in pairs});z={}
   for m in METRICS:
    full=weighted(pairs,m); deletions={':'.join(k):weighted(pairs,m,k) for k in books};z[m]={'full':full,'delete':deletions,'reversals':[k for k,v in deletions.items() if full and v and full['mean']*v['mean']<0],'ties':[k for k,v in deletions.items() if v and abs(v['mean'])<1e-12], 'delete_mean_range':[min(v['mean'] for v in deletions.values() if v),max(v['mean'] for v in deletions.values() if v)] if any(deletions.values()) else None,'delete_signs':{k:('positive' if v['mean']>1e-12 else 'negative' if v['mean']< -1e-12 else 'zero') if v else 'undefined' for k,v in deletions.items()}}
   contrasts[f'{study}:{a}-{b}']=z
 return {'cells':out,'contrasts':contrasts}
def bootstrap(rows,draws=1000,seed=6262026):
 rng=random.Random(seed); by=collections.defaultdict(dict)
 for r in rows:by[r['study'],r['language'],str(r['book'])].setdefault(r['trial'],{})[r['family']]=r
 studies=sorted({r['study'] for r in rows});result={}
 for study in studies:
  groups={k:v for k,v in by.items() if k[0]==study};families=sorted({r['family'] for r in rows if r['study']==study}); bins=collections.defaultdict(list)
  for _ in range(draws):
   sample=[]
   for (s,l,b), trials in sorted(groups.items()):
    ts=sorted(trials)
    for i in range(len(ts)):
     t=ts[rng.randrange(len(ts))];sample.extend(trials[t].values())
   for f in families:
    rr=[x for x in sample if x['family']==f]
    for m in METRICS:
     x=weighted(rr,m)
     if x:bins[f,m].append(x['mean'])
   for a,b in itertools.combinations(families,2):
    ra=[x for x in sample if x['family']==a]; rb=[x for x in sample if x['family']==b]
    for m in METRICS:
     x,y=weighted(ra,m),weighted(rb,m)
     if x and y:bins[a+'-'+b,m].append(x['mean']-y['mean'])
  for (f,m),values in bins.items():
   values.sort();result[f'{study}:{f}:{m}']={'n_draws':len(values),'interval':[values[math.ceil(.025*len(values))-1],values[math.ceil(.975*len(values))-1]] if values else None}
 return {'seed':seed,'draws':draws,'method':'within study, language and book, resample whole trial blocks with all families together; fixed books','results':result}
def rankings(aggregated):
 out={}
 for study in ('570','582'):
  cells={k.split(':',1)[1]:v for k,v in aggregated['cells'].items() if k.startswith(study+':')}
  if not cells:continue
  for m in METRICS:
   books=next(iter(cells.values()))['metrics'][m]['delete'].keys();situations=['FULL']+list(books);ranks={}
   for situation in situations:
    vals={f:(z['metrics'][m]['standardized'] if situation=='FULL' else z['metrics'][m]['delete'][situation]) for f,z in cells.items()};vals={f:v['mean'] for f,v in vals.items() if v is not None}
    ranks[situation]={f:1+sum(other>v+1e-12 for other in vals.values()) for f,v in vals.items()}
   out[f'{study}:{m}']={'ranks':ranks,'changed':{k:[f for f in ranks['FULL'] if ranks[k].get(f)!=ranks['FULL'][f]] for k in books},'tied':{k:[f for f,r in ranks[k].items() if list(ranks[k].values()).count(r)>1] for k in situations}}
 return out
