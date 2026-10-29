import os,sys,json,hashlib,itertools,math,collections,csv,time,datetime
from pathlib import Path
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
O=Path(__file__).resolve().parent; G=O/'generated'; A=Path('/Users/vycdev/code/NoitaEyePuzzle/results/joint_corner_encoder_20261029'); B=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029')
def dump(p,x): Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);h=hashlib.sha256();n=0
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):n+=len(chunk);h.update(chunk)
 return dict(path=str(p.resolve()),bytes=n,sha256=h.hexdigest())
def rows(p):
 with open(p) as f:return [json.loads(s) for s in f if s.strip()]
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); print(stage,now.isoformat(),flush=True)
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat()))+'\n')
 assert (now-datetime.datetime.fromisoformat('2026-10-29T18:50:42+00:00')).total_seconds()<10800

def recount(S):
 total=opp=0
 for a,b in itertools.combinations(S,2):
  d=0
  while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
  assert d>0 and d<min(len(a),len(b))
  for k in range(1,33):
   if d+k<min(len(a),len(b)):opp+=1;total+=a[d+k]==b[d+k]
 assert opp>0
 return total,opp

def auth():
 clock('input authentication start')
 selected=[]
 for base,manifest,names in [(A,'GENERATED_MANIFEST.json',['pilot_jobs.json','pilot_packets.jsonl','pilot_scores.jsonl']),(B,'GENERATED_MANIFEST_V2.json',['main_v2_jobs.json','main_v2_packets.jsonl','main_v2_scores.jsonl'])]:
  entries=json.loads((base/manifest).read_text())['files']
  for name in names:
   p=base/'generated'/name; expected=[x for x in entries if Path(x['path']).name==name and ('controller_' not in x['path'])];assert len(expected)==1,(p,len(expected))
   actual=pin(p);assert actual['sha256']==expected[0]['sha256'] and actual['bytes']==expected[0]['bytes'];selected.append(actual)
 for x in json.loads((B/'INPUT_CLOSURE.json').read_text())['files']:
  assert pin(x['path'])==x,x['path']
 for p in [A/'protocol.json',A/'protocol.sha256',A/'GENERATED_MANIFEST.json',A/'MODULE_PINS.json',A/'CASES.csv',B/'PROTOCOL_V2.json',B/'INPUT_CLOSURE.json',B/'GENERATED_MANIFEST_V2.json',B/'PIPELINE_SEAL_V2.json']:
  selected.append(pin(p))
 assert hashlib.sha256((A/'protocol.json').read_bytes()).hexdigest()==(A/'protocol.sha256').read_text().strip()
 for x in json.loads((B/'PIPELINE_SEAL_V2.json').read_text())['files']:assert pin(x['path'])==x
 out=[]
 for base,prefix in [(A,'pilot'),(B,'main_v2')]:
  jobs=json.loads((base/'generated'/f'{prefix}_jobs.json').read_text());packets=rows(base/'generated'/f'{prefix}_packets.jsonl');scores=rows(base/'generated'/f'{prefix}_scores.jsonl');assert len(jobs)==len(packets)==len(scores)
  ids=set()
  for j,p,s in zip(jobs,packets,scores):
   key=(p['id'],p['trial'],p.get('control',False));assert key not in ids;ids.add(key)
   assert all(p[k]==v for k,v in j.items());assert (s['id'],s['trial'],s.get('control',False))==key and p['book']==s['book'] and p['language']==s['language']==p['book']['language']
   s2,op=recount(p['S']);assert s2==p['values']['S2']==s['S2'] and op==p['values']['opportunities32'];assert p['language']==('en' if p['trial']%9<3 else 'fi')
   out.append(dict(study='229' if base==A else '234',id=p['id'],trial=p['trial'],language=p['language'],book=p['book']['id'],S2=s2,control=p.get('control',False)))
  if base==B:
   for p,q in zip(packets[::2],packets[1::2]):assert (p['id'],q['id'])==('T0','TB3') and p['trial']==q['trial'] and p['book']==q['book'] and p['key']==q['key'] and p['source_hash']==q['baseline_source_hash']
  else:
   by=collections.Counter(p['trial'] for p in packets);assert len(by)==32 and set(by.values())=={12}
   with (A/'CASES.csv').open() as f: cases=list(csv.DictReader(f))
   assert len(cases)==len(packets)
   # match scalar identities independently against compact table
   index={(x['id'],int(x['trial']),x['control'].lower()=='true'):x for x in cases}
   for p in packets:assert int(index[(p['id'],p['trial'],p['control'])]['S2'])==p['values']['S2']
 dump(G/'recount_rows.json',out);dump(O/'INPUT_AUTH.json',dict(status='PASS',selected=selected,closure=B.joinpath('INPUT_CLOSURE.json').as_posix(),rows=len(out)));clock('input authentication checkpoint')
if __name__=='__main__':auth()
