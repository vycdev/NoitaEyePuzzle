import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
import pathlib, json, hashlib, importlib.util, datetime
P=pathlib.Path
L1=P('/Users/vycdev/code/NoitaEyePuzzle'); L2=P('/Users/vycdev/code/NoitaEyePuzzle-lane2')
A=L1/'results/marathon11_20261029'; B=L2/'results/tc_lag_profile_20261029'; OUT=P(__file__).resolve().parent

def read(p): return json.loads(p.read_text())
def digest(p):
 b=p.read_bytes(); return len(b),hashlib.sha256(b).hexdigest()
def verify(e,root):
 p=P(e['path']); p=p if p.is_absolute() else root/p
 n,h=digest(p); assert n==e['bytes'] and h==e['sha256'],str(p)
 return str(p)
def load(name,p):
 spec=importlib.util.spec_from_file_location(name,p); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def eq(a,b,path=''):
 if isinstance(a,dict):
  assert set(a)==set(b),path
  for k in a:eq(a[k],b[k],path+'/'+k)
 elif isinstance(a,list):
  assert len(a)==len(b),path
  for i,(x,y) in enumerate(zip(a,b)):eq(x,y,path+'/'+str(i))
 elif isinstance(a,(float,int)) and not isinstance(a,bool):assert isinstance(b,(float,int)) and abs(a-b)<=1e-9,(path,a,b)
 else:assert a==b,(path,a,b)

checks=[]
for folder,root in [(A,L1),(B,L2)]:
 for f in ['IMPLEMENTATION_COMMITMENT.json','GENERATED_MANIFEST.json']:
  d=read(folder/f)
  for group in ('inputs','implementation','files'):
   for e in d.get(group,[]):
    if 'path' in e and 'sha256' in e:checks.append(verify(e,root))
sha=(A/'PROTOCOL.sha256').read_text().strip(); assert digest(A/'PROTOCOL.json')[1]==sha
s=load('shape140',B/'shape.py');o=load('onset140',B/'onset.py')
eq(s.fixtures(),read(B/'HAND_FIXTURE.json'))
# Authenticate the TB3 source packets and the saved step140 scores before reading.
history=L2/'results/tc_late_onset_20261029'; manifest=read(history/'GENERATED_MANIFEST.json')
entries=manifest.get('files',manifest) if isinstance(manifest,dict) else manifest
for name in ('confirm_packets.jsonl',):
 e=next(e for e in entries if e['path'].endswith('/'+name));verify(e,L2)
scores={}
for line in (B/'generated/saved_shape_scores.jsonl').open():
 q=json.loads(line)
 if q.get('id')=='TB3' and len(scores)<8:scores[q['trial']]=q
assert len(scores)==8
seen=[]
for line in (history/'generated/confirm_packets.jsonl').open():
 p=json.loads(line)
 if p.get('id')!='TB3' or p['trial'] not in scores:continue
 q=scores[p['trial']]; z=o.recount(p['S']);shape=s.from_lags(z['lag_counts'],z['opportunities'])
 for k in ('lag_counts','opportunities','bins','S2','E8','P8','median_onset','pairs_with_returns'):eq(z[k],q[k],k)
 for k in ('shape','R_early','R_flat'):eq(shape[k],q[k],k)
 seen.append(p['trial'])
assert len(seen)==8 and set(seen)==set(scores)
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PARTIAL_PRECHECK_ONLY','authenticated_manifest_entries':len(checks),'protocol107_sha256':sha,'shape_hand_fixture':'PASS','tb3_saved_packets':seen,'tb3_fields':'64 lag counts and opportunities, bins, S2, E8, P8, median onset, pairs with returns, shape and ratios; exact discrete, floats tolerance 1e-9','precheck_complete':False,'fresh_draws':0,'not_done':['Pinned runtime import closure and historical 107 replay of 16 packets with complete field checklist','Implement and freeze four laws and independent decoding and boundary fixtures','Pilot and main']}
(OUT/'AUDIT.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
