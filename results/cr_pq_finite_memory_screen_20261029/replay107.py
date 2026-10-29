import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import pathlib,json,hashlib,shutil,subprocess,time,datetime
P=pathlib.Path; L1=P('/Users/vycdev/code/NoitaEyePuzzle'); OUT=P(__file__).resolve().parent; G=OUT/'generated'; R=G/'runtime'
def h(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def load(p):return json.loads(p.read_text())
A=L1/'results/marathon11_20261029'; commit=load(A/'IMPLEMENTATION_COMMITMENT.json')
# Copy only authenticated execution dependencies and public books, never private inputs.
receipts=[]
for e in commit['inputs']+commit['implementation']:
 src=P(e['path']); old=h(src);assert old['bytes']==e['bytes'] and old['sha256']==e['sha256']
 if not str(src).startswith(str(L1)+'/'):continue
 dest=R/src.relative_to(L1);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
 new=h(dest);assert new['sha256']==old['sha256'];receipts.append({'original':old,'runtime':new})
(G/'runtime_manifest.json').write_text(json.dumps(receipts,indent=2)+'\n')
for e in load(A/'PROTOCOL.json')['pins']:
 src=P(e['path'])
 if not str(src).startswith(str(L1)+'/'): continue
 old=h(src); assert old['sha256']==e['sha256'] and old['bytes']==e['bytes']
 dest=R/src.relative_to(L1); dest.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(src,dest); receipts.append({'original':old,'runtime':h(dest)})
(G/'runtime_manifest.json').write_text(json.dumps(receipts,indent=2)+'\n')
# Selection is first 3 per completed encoder, capped at 16 in stored packet order.
manifest=load(A/'GENERATED_MANIFEST.json'); orig=A/'generated/screen_packets.jsonl'; rec=next(x for x in manifest['files'] if x['path'].endswith('/screen_packets.jsonl'))
assert h(orig)['sha256']==rec['sha256'] and h(orig)['bytes']==rec['bytes']
quota={'EX16':3,'LD20':3,'SW4':3,'AS':3,'DL':2,'CF20':2}; selected=[]
with orig.open() as f:
 for line in f:
  q=json.loads(line);i=q['id']
  if quota.get(i,0)>0:selected.append(q);quota[i]-=1
assert len(selected)==16 and not any(quota.values())
jobs=[{k:q[k] for k in ('id','trial','stage','detect')} for q in selected]
(G/'historical_jobs.json').write_text(json.dumps(jobs)+'\n')
dst=G/'historical_replay.jsonl'
env=dict(os.environ,NOITA_DATA_ROOT=str(R),TMPDIR=str(G),XDG_CACHE_HOME=str(G))
with (G/'historical_replay.log').open('w') as log:
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(R/'results/marathon11_20261029/worker.cjs'),'batch',str(G/'historical_jobs.json'),str(dst),str(time.time()+300)],env=env,stdout=log,stderr=log,check=True,timeout=300)
new=[json.loads(x) for x in dst.read_text().splitlines()];assert new==selected
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'packets':len(new),'ids':{i:sum(q['id']==i for q in new) for i in quota},'packet_full_equality':'PASS','scope':'Historical worker replay only; equality covers all serialized fields, not independent scoring or new encoder validation.','runtime_manifest':h(G/'runtime_manifest.json'),'saved_packet_file':h(orig),'jobs':h(G/'historical_jobs.json'),'output':h(dst),'fresh_draws':0}
(OUT/'REPLAY107.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
