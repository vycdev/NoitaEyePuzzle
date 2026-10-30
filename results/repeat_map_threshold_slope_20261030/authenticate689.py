import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[x]='1'
import json,hashlib,collections,pathlib,time,datetime
root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
out=pathlib.Path(__file__).resolve().parent
base=root/'results/repeat_map_delay_tension_20261030/generated/main'
manifest=json.load(open('results/repeat_map_delay_tension_20261030/GENERATED_MANIFEST.json'))
start=time.monotonic(); pins={}
for name in ('jobs.json','packets.jsonl','rows.jsonl'):
 p=base/name; ref=next(x for x in manifest['files'] if x['path'].endswith('/main/'+name)); h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 pins[name]={'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest(),'expected_sha256':ref['sha256'],'match':h.hexdigest()==ref['sha256'] and p.stat().st_size==ref['bytes']}
assert all(x['match'] for x in pins.values())
jobs=json.load(open(base/'jobs.json')); counts=collections.Counter(); alloc=collections.Counter(); ids=set(); support={}; discrepancies=[]
with open(base/'packets.jsonl') as pf,open(base/'rows.jsonl') as rf:
 for i,(pl,rl) in enumerate(zip(pf,rf)):
  p=json.loads(pl); r=json.loads(rl); j=jobs[i]; key=(p['trial'],p['id'])
  if key in ids or any(p[k]!=r[k] or p[k]!=j[k] for k in ('trial','id','stage')) or p['control']!=r['control']: discrepancies.append([i,'identity',key])
  ids.add(key); counts[p['id']]+=1; alloc[(p['id'],p['language'],str(p['book']['id']))]+=1
  s=(p['source_hash'],p['language'],p['book']); old=support.setdefault(p['trial'],s)
  if old!=s or p['book']!=r['book'] or p['language']!=r['language']: discrepancies.append([i,'support',key])
 assert not pf.readline() and not rf.readline()
assert len(ids)==len(jobs)==45056 and counts=={'K0':16384,'R_6_3':16384,'R_8_0':4096,'R_6_2':4096,'R_4_3':4096} and not discrepancies
v={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-start,'pins':pins,'carriers':len(ids),'unique_trials':len(support),'arm_counts':dict(counts),'allocation':{'/'.join(k):v for k,v in sorted(alloc.items())},'discrepancies':discrepancies,'scope':'saved packet/row/job byte authentication and identity, book and shared source-hash equality; scientific values not independently validated'}
(out/'INPUTS.json').write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
