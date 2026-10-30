import json, pathlib, collections, sys, random
import run619 as R
D=R.D;G=R.G
rows=json.loads((G/'main/rows.json').read_text());ps=R.load(); by={(st,q['trial'],q['id']):q for st,qs in ps.items() for q in qs}
w=json.loads((D/'WITNESSES_GE13.json').read_text());verified=[]
for x in w:
 q=by[x['study'],x['trial'],x['family']];R.physical(q);r=R.analyze(q['S'],R.vector);pair=next(p for p in r['pairs'] if p['pair']==x['pair']);assert [x['start'],x['end']] in pair['runs'];assert x['opening_length']==pair['d'];verified.append(x)
locations=[];deletions=[]
for st in ['597','598']:
 for arm in sorted({r['family'] for r in rows if r['study']==st}):
  rs=[r for r in rows if r['study']==st and r['family']==arm];top=max(r['full']['Lmax'] for r in rs)
  for r in rs:
   if r['full']['Lmax']==top:
    for p in r['pairs']:
     for a,b in p['runs']:
      if b-a+1==top:locations.append({'study':st,'family':arm,'trial':r['trial'],'language':r['language'],'pair':p['pair'],'opening_length':p['d'],'start':a,'end':b,'lag_start':a-p['d'],'lag_end':b-p['d'],'length':top})
  changes={k:dict(sorted(collections.Counter(str(r['deleted'][k]-r['full'][k]) if r['deleted'][k] is not None and r['full'][k] is not None else 'missing' for r in rs).items())) for k in ['Lmax','N4','N8','RF']}
  deletions.append({'study':st,'family':arm,'n':len(rs),'changes_deleted_minus_full':changes})
R.save(D/'LONGEST_LOCATIONS.json',locations);R.save(D/'DELETION_CHANGES.json',deletions)
R.save(D/'WITNESS_VERIFICATION.json',{'status':'PASS','count':len(verified),'physical_encode_decode_and_independent_intervals':verified})
R.stamp('witness_and_location_validation')
manifest=[]
for p in sorted(G.rglob('*')):
 if p.is_file():
  b=p.read_bytes();manifest.append({'path':str(p.relative_to(D)),'bytes':len(b),'sha256':R.hashlib.sha256(b).hexdigest()})
R.save(D/'GENERATED_MANIFEST.json',{'files':manifest})
lagchecks=0
for st,qs in ps.items():
 jobs=json.loads((R.paths[st]/'jobs.json').read_text()); identities={(q['trial'],q['id']) for q in qs}
 if st=='597': assert {q['trial'] for q in qs}==set(jobs['trials']) and jobs['stage']=='main'
 else: assert identities=={(j['trial'],j['id']) for j in jobs} and all(j['stage']=='main' for j in jobs)
 path=R.paths[st]/('scores.json' if st=='597' else 'scores.jsonl'); scores=json.loads(path.read_text()) if st=='597' else [json.loads(x) for x in path.open()];sb={(s['trial'],s['id']):s for s in scores};assert set(sb)==identities
 for q in qs:
  z=R.analyze(q['S'],R.vector);lags=[0]*64
  for p in z['pairs']:
   for a,b in p['runs']:
    for i in range(a,b+1):lags[i-p['d']-1]+=1
  assert lags==sb[q['trial'],q['id']]['lag_counts'];lagchecks+=1
runs=json.loads((G/'runs_ge4.json').read_text()); counts=collections.Counter((x['study'],x['family'],'/'.join(x['pair'])) for x in runs)
R.save(D/'PAIR_RUN_COUNTS.json',[{'study':st,'family':f,'pair':pair,'runs_ge4':n} for (st,f,pair),n in sorted(counts.items())])
R.save(D/'LAG_VALIDATION.json',{'status':'PASS','carrier_lag_vectors':lagchecks,'all_job_and_score_identities_match':True})
R.stamp('all_saved_lag_validation')
manifest=[]
for p in sorted(G.rglob('*')):
 if p.is_file():
  b=p.read_bytes();manifest.append({'path':str(p.relative_to(D)),'bytes':len(b),'sha256':R.hashlib.sha256(b).hexdigest()})
R.save(D/'GENERATED_MANIFEST.json',{'files':manifest})
