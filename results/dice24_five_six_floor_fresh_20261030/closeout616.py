import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json,hashlib,pathlib,collections,random,datetime
from stats616 import ARMS
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
q=[json.loads(s) for s in (G/'main.jsonl').read_text().splitlines()];rows=json.loads((P/'ROWS.json').read_text());d={(r['trial'],r['id']):r for r in rows};ts=sorted({r['trial'] for r in rows});by={(r['trial'],r['id']):r for r in q};assert len(q)==512
for t in ts:
 assert by[t,'DICE24']['source_hash']==by[t,'K0']['source_hash']
 for a in ('DICE24','K0'):
  assert all(all(x!=y for x,y in zip(s,s[1:])) for s in by[t,a]['S'])
nulls=[x for x in q if x['control'] and not x.get('FAIL')]
assert len(nulls)==256
summary={'carriers':len(q),'original_physical_characters':sum(sum(map(len,x['S'])) for x in q if not x['control']),'nulls_verified':len(nulls),'maximum_residual_attempts':max(max(x['null_receipt']['attempts']) for x in nulls),'null_failures':sum(bool(x.get('FAIL')) for x in q),'source_hash_equal_in_every_block':True,'original_no_doubles':True,'gain_ids':{a:[t for t in ts if d[t,a]['gain']] for a in ARMS}}
rng=random.Random(616300001);effects={}
for lang in ('en','fi','pooled'):
 group=[t for t in ts if lang=='pooled' or d[t,'DICE24']['language']==lang];strata=[[t for t in group if d[t,'DICE24']['language']==l] for l in ('en','fi')]
 for name,a,b,f in [('null_family_J5','DICE24_NULL','K0_NULL','J5'),('null_family_J6','DICE24_NULL','K0_NULL','J6'),('original_family_C5','DICE24','K0','C5'),('original_family_C6','DICE24','K0','C6'),('DICE_orig_null_J5','DICE24','DICE24_NULL','J5'),('DICE_orig_null_J6','DICE24','DICE24_NULL','J6'),('null_family_C5','DICE24_NULL','K0_NULL','C5'),('null_family_C6','DICE24_NULL','K0_NULL','C6')]:
  def val(t):return int(d[t,a][f])-int(d[t,b][f])
  boot=sorted(sum(val(rng.choice(s)) for s in strata for _ in s)/len(group) for _ in range(10000));effects[lang+'/'+name]={'mean':sum(val(t) for t in group)/len(group),'interval':[boot[250],boot[9750]]}
save(P/'AUDIT.json',summary);save(P/'DESCRIPTIVE.json',effects)
files=[]
for p in sorted(G.rglob('*')):
 if p.is_file() and 'tmp' not in p.parts and 'cache' not in p.parts:
  data=p.read_bytes();files.append({'path':str(p.relative_to(P)),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
save(P/'GENERATED_MANIFEST.json',{'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files,'regeneration':'See REPRODUCE.md; bulk includes interrupted unscored pilot and serialized power fixtures.'})
print(json.dumps(summary,indent=2))
