import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[x]='1'
import json,hashlib,pathlib,collections,time,datetime
D=pathlib.Path(__file__).resolve().parent;root=D.parents[1];old=root/'results/repeat_map_delay_tension_20261030';src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main'); F=D/'generated/factory'
def sha(b):return hashlib.sha256(b).hexdigest()
def jsonsha(v):return sha(json.dumps(v,ensure_ascii=False,separators=(',',':')).encode())
t=time.monotonic();entries=json.load(open(old/'AUTHENTICATION.json'))['files'];checked=[]
for e in entries:
 marker='/reused611/'
 if marker in e['path']:
  rel=e['path'].split(marker,1)[1];p=F/'reused611'/rel
  assert p.exists() and p.stat().st_size==e['bytes'] and sha(p.read_bytes())==e['sha256'],str(p)
  checked.append({'path':rel,'bytes':e['bytes'],'sha256':e['sha256']})
assert checked
p=F/'worker661.cjs';seal=json.load(open(old/'PRE_FRESH_SEAL.json'));entry=next(x for x in seal['files'] if x['path'].endswith('/worker661.cjs'));assert p.stat().st_size==entry['bytes'] and sha(p.read_bytes())==entry['sha256']
trials={};n=0;bad=[];book_counts=collections.Counter();roles=collections.defaultdict(set);jobs=json.load(open(src/'jobs.json'))
with open(src/'packets.jsonl') as f:
 for i,line in enumerate(f):
  p=json.loads(line);j=jobs[i];n+=1
  if jsonsha(p['pt'])!=p['source_hash'] or jsonsha(p['key'])!=p['key_hash'] or p['null']!=j['null'] or p['stage']!=j['stage']:bad.append([i,p['trial'],p['id']])
  oldsource=trials.setdefault(p['trial'],p['source_hash']);assert oldsource==p['source_hash'];roles[p['trial']].add(p['id']);book_counts[(p['id'],p['language'],str(p['book']['id']))]+=1
assert n==45056 and not bad and all(s in ({'K0','R_6_3'},{'K0','R_6_3','R_8_0','R_6_2','R_4_3'}) for s in roles.values())
v={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seconds':time.monotonic()-t,'packet_objects':n,'source_and_key_json_sha_recomputed':n,'shared_source_hash_and_original_trial_roles_verified':True,'factory_644_pinned_files':checked,'worker_661_pin':entry,'bad':bad,'scope':'All source/key JSON digests, common sources and factory files actually used by replay, checked against historical 644/661 pins; no new books or Eye arrays opened.'}
(D/'AUTHENTICATED_SOURCES.json').write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
print(json.dumps({'status':v['status'],'packets':n,'pinned_factory_files':len(checked),'seconds':v['seconds']}),flush=True)
