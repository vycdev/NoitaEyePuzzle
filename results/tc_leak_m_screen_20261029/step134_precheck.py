import os,sys,json,hashlib,subprocess,time,datetime,pathlib,importlib.util
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
sys.dont_write_bytecode=True
O=pathlib.Path(__file__).resolve().parent;G=O/'generated';OLD=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029');ROOT=O.parents[1];sys.path.insert(0,str(O));sys.path.insert(0,str(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts')))
import step134_independent as V,step134_onset as onset,marathon8b_card_20261029 as C
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
 with p.open() as f:return [json.loads(x) for x in f]
def clock(stage):
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now(),'elapsed_seconds':time.time()-1793283567})+'\n')
def run():
 clock('precheck start');p=json.loads((OLD/'PROTOCOL.json').read_text());assert sha(OLD/'PROTOCOL.json')==(OLD/'PROTOCOL.sha256').read_text().strip()
 records=[]
 for source,key in [(p,'pins'),(json.loads((OLD/'PROVENANCE.json').read_text()),'inputs'),(json.loads((OLD/'GENERATED_MANIFEST.json').read_text()),'files')]:
  for z in source[key]:
   q=pathlib.Path(z['path']);assert q.is_file() and q.stat().st_size==z['bytes'] and sha(q)==z['sha256'],str(q);records.append(z)
 (O/'DEPENDENCIES.json').write_text(json.dumps({'authenticated_records':records,'status':'PASS'},indent=2)+'\n')
 packets=rows(OLD/'generated/pilot_packets.jsonl');scores=rows(OLD/'generated/pilot_scores.jsonl');saved={(x['id'],x['trial']):x for x in scores};selected=[]
 for family in ['TC-m12-L3','UNIFORM-m12']:
  selected.extend([x for x in packets if x['id']==family][:8])
 assert len(selected)==16
 jobs=[{k:q[k] for k in ['stage','id','m','level','c','trial']} for q in selected];src=G/'replay_jobs.json';dst=G/'replay_packets.jsonl';src.write_text(json.dumps(jobs)+'\n')
 env=os.environ.copy();env.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'step134_replay.cjs'),str(src),str(dst),str(time.time()+900)],env=env,check=True,timeout=900)
 replay=rows(dst);checks=[];mx=0
 for a,b in zip(selected,replay):
  assert a==b,('packet mismatch',a['id'],a['trial']);assert V.decode(b)==b['pt'];s=C.score(b)[0];s.update(onset.recount(b['S']));r=saved[b['id'],b['trial']]
  for k in ['flatness','b','bc','T_b','T_bc','EW_b','C6','S2','E8']:
   actual=b['values']['C6'] if k=='C6' else s[k]; expected=r[k]
   assert (actual is None)==(expected is None),(k,actual,expected)
   if actual is not None:
    d=abs(actual-expected);mx=max(mx,d);assert d<=1e-9,(k,d)
  for k in ['doubles','passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits','joint']:assert s[k]==r[k],(k,s[k],r[k])
  assert all(x!=y for seq in b['S'] for x,y in zip(seq,seq[1:]));assert all(all(b['key']['actions'][a][pos]!=b['key']['read'][a] for pos in b['key']['read']) for a in range(len(b['key']['read'])));assert sum(x['guards'] for x in b['trace'])==0
  checks.append({'id':b['id'],'trial':b['trial'],'packet_key_source_ciphertext_equal':True,'physical_decode':True})
 z={'status':'PRECHECK_PASS','utc':now(),'packets':checks,'max_scalar_error':mx,'authenticated_dependency_records':len(records),'protocol_sha256':sha(O/'PROTOCOL.json')};(O/'PRECHECK.json').write_text(json.dumps(z,indent=2)+'\n');clock('PRECHECK_PASS');print(json.dumps(z))
if __name__=='__main__':run()
