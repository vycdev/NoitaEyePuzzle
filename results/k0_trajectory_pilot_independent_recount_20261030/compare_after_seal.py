import pathlib,json,hashlib,statistics,sys,copy,importlib.util
import numpy as np
P=pathlib.Path(__file__).resolve().parent; OLD=P.parent/'k0_complete_prose_onset_20261030'; G=P/'generated'
sys.path.insert(0,str(P));import recount_v2 as R
sys.path.insert(0,str(OLD));import instrument, report
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((OLD/'GENERATED_MANIFEST.json').read_text()); targets=['generated/pilot_a/packets.jsonl','generated/pilot_a/measured.json','generated/pilot_a/report.md'];check={}
for t in targets:
 p=OLD/t; expected=next(x['sha256'] for x in manifest if x['path'].endswith(t));assert h(p)==expected;check[t]={'sha256':h(p),'bytes':p.stat().st_size}
freeze=json.loads((OLD/'FREEZE.json').read_text())
for name in ('instrument.py','report.py','pilot_jobs.json'):
 p=OLD/name;expected=next(x['sha256'] for x in freeze['task_code_and_schedule'] if x['path'].endswith('/'+name));assert h(p)==expected;check[name]={'sha256':h(p),'bytes':p.stat().st_size}
seal=json.loads((P/'SEAL_V2.json').read_text());assert h(G/'independent_v2.json')==seal['independent_sha256']
z=json.loads((G/'independent_v2.json').read_text()); old=json.loads((OLD/'generated/pilot_a/measured.json').read_text()); jobs=json.loads((OLD/'pilot_jobs.json').read_text());packets=[json.loads(l) for l in (OLD/'generated/pilot_a/packets.jsonl').read_text().splitlines()]
assert len(z['groups'])==len(packets)==8 and len(old['rows'])==16
for i,(g,p,job) in enumerate(zip(z['groups'],packets,jobs)):
 assert g['identity']==job and {x:p[x] for x in ('trial','language','book_id')}==job
 for arm in range(2):
  r=old['rows'][2*i+arm]; assert (r['trial'],r['language'],r['book_id'],r['arm'])==(job['trial'],job['language'],job['book_id'],('NAT','UNIFORM_PARTITION')[arm])
  assert r['pairs']==g['records'][arm]==p['forecast'][arm]
  c=g['counts'][arm];o=instrument.calc([r]);
  for x,y in [('hits','hits'),('opp','opportunities'),('event','events'),('risk','risk'),('S2','S2'),('E8','E8')]: assert c[x]==o[y]
# Independent aggregation and original six bootstrap statistics, using sealed indices.
def calc(ix,arm):
 c=R.aggregate([z['groups'][i]['counts'][arm] for i in ix]); h=c['H'];return {'d':c['counts'][1]/c['opportunities'][1]-c['counts'][0]/c['opportunities'][0], 'E8':c['E8'],'H':h[1]/h[0] if h[0] is not None and h[1] is not None and h[0] else None,'c':c}
for lang in ('en','fi','balanced'):
 ix=[i for i,g in enumerate(z['groups']) if lang=='balanced' or g['identity']['language']==lang]
 for arm in range(2):
  name=('NAT','UNIFORM_PARTITION')[arm];v=calc(ix,arm);ref=old['comparison'][lang][name];p=ref['pooled'];c=v['c']
  for x,y in [('hits','hits'),('opp','opportunities'),('event','events'),('risk','risk'),('S2','S2'),('E8','E8')]:assert c[x]==p[y]
  for j,bin in enumerate(p['bins']):
   assert (c['counts'][j],c['opportunities'][j],c['events'][j],c['risks'][j])==(bin['hits'],bin['opportunities'],bin['events'],bin['risk'])
   assert abs(c['H'][j]-bin['hazard'])<1e-14
  assert abs(v['H']-p['H'])<1e-14
  cs=[z['groups'][i]['counts'][arm] for i in ix]; assert statistics.median(c['S2'] for c in cs)==ref['median_S2']; assert statistics.median(c['E8'] for c in cs if c['E8'] is not None)==ref['median_E8'];assert sum(c['E8'] is None for c in cs)==ref['undefined_E8']
samples=[]
for ix in z['indices']:
 a,b=calc(ix,0),calc(ix,1);samples.append([a['d'],a['d']-b['d'],a['E8'],b['E8'],a['H'],b['H']])
intervals=[]
for j in range(6):
 v=[x[j] for x in samples if x[j] is not None];intervals.append({'lower':float(np.quantile(v,.0125)),'upper':float(np.quantile(v,.9875)),'undefined':len(samples)-len(v)})
for a,b in zip(intervals,old['comparison']['contrasts']['intervals']):
 assert a['undefined']==b['undefined'] and abs(a['lower']-b['lower'])<1e-14 and abs(a['upper']-b['upper'])<1e-14
orig=report.render(old,jobs);assert orig==(OLD/'generated/pilot_a/report.md').read_text()==(OLD/'PILOT.md').read_text()
# Exercise actual historical serialized consumer after seal, including rehashed mutations.
p=packets[0]; instrument.packet(json.loads(json.dumps(p)))
faults={}
for name in ('forecast_lag','partition','book','action'):
 q=copy.deepcopy(p)
 if name=='forecast_lag':q['forecast'][0][0]['hits'][0]^=1
 if name=='partition':q['control'][1][0]=(q['control'][1][0]+1)%len(q['key']['read'])
 if name=='book':q['book']['id']+=1
 if name=='action':
  for a,pairs in enumerate(q['key']['core_pairs']):
   t=list(range(len(q['key']['deck'])))
   for x,y in reversed(pairs):t[x],t[y]=t[y],t[x]
   q['key']['actions'][a]=[q['key']['S'][x] for x in t]
  assert q['key']['actions']!=p['key']['actions']
 raw=json.dumps(q,sort_keys=True).encode()
 try: instrument.packet(json.loads(raw)); faults[name]='ACCEPTED'
 except (AssertionError,ValueError,IndexError):faults[name]='rejected'
 assert faults[name]=='rejected'
q=copy.deepcopy(old);q['comparison']['balanced']['NAT']['pooled']['bins'][0]['opportunities']+=1
try:report.render(q,jobs);raise RuntimeError('historical report accepted denominator mutation')
except AssertionError:faults['report_denominator']='rejected'
# Correct original contrast; initial independent v2 instead used bins 17–32 vs 1–4.
a,b=calc(list(range(8)),0),calc(list(range(8)),1)
results={'authenticated':check,'group_arms':16,'pairs':576,'pair_lag_positions':sum(len(p['hits']) for g in z['groups'] for arm in g['records'] for p in arm),'records_and_saved_forecasts':'exact','raw_counts_and_summaries':'exact','historical_report_and_pilot':'byte exact','intervals':intervals,'NAT_late_minus_early':a['d'],'paired_change':a['d']-b['d'],'post_seal_historical_mutations':faults,'v2_wrong_contrast':z['bootstrap']['interval'],'witness':'v2 used 17–32 minus 1–4; historical contrast uses 5–8 minus 1–4; corrected here post-seal, not regraded as frozen.'}
(G/'comparison.json').write_text(json.dumps(results,sort_keys=True,indent=2)+'\n');print(json.dumps(results,indent=2))
