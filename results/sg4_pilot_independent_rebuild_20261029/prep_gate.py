import collections,json,hashlib,math,time
from pathlib import Path
from aggregate import aggregate
from closure_oracle import enumerate_cycles,audit_structure
from verify import validate
base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/sg4_context_gate_test_20261029');manifest=json.loads((base/'GENERATED_MANIFEST.json').read_text())
for name in ('pilot_packets.jsonl','pilot_jobs.json'):
 p=base/'generated'/name;z=next(x for x in manifest['files'] if x['path']==str(p));b=p.read_bytes();assert len(b)==z['bytes'] and hashlib.sha256(b).hexdigest()==z['sha256']
p=[json.loads(s) for s in (base/'generated/pilot_packets.jsonl').open()];jobs=json.loads((base/'generated/pilot_jobs.json').read_text());assert len(p)==len(jobs)==96
by=collections.defaultdict(list)
for x in p:by[x['trial']].append(x)
assert len(by)==48
for t,a in by.items():
 assert [x['id'] for x in a]==['SG4','TB3'] and all(x['stage']=='pilot' and not x['control'] for x in a)
 assert a[0]['language']==a[1]['language'] and a[0]['pt']==a[1]['pt'] and a[0]['source_hash']==a[1]['source_hash'] and a[0]['base_key_hash']==a[1]['base_key_hash']
 for k in ('deck','read'):assert a[0]['key'][k]==a[1]['key'][k]
 for x,y in (('F','regionF'),('N','regionN')):assert a[0]['key'][x]==a[1]['key'][y]
assert collections.Counter(a[0]['language'] for a in by.values())=={'en':24,'fi':24}
r=[json.loads(s) for s in open('generated/pilot8_v2.jsonl')];assert len(r)==16
for q,x in zip(p,r):validate(q,x)
a=aggregate(r,8);assert len(a['criteria'])==11
start=time.monotonic();checks=[]
for pkt,x in zip(p,r):
 for k,v in audit_structure(pkt['S'],x['detected']).items():assert v==x[k],k
 z=enumerate_cycles(x['detected'],2)
 if z['status']=='EXACT':
  if x['closure_status']=='EXACT':assert z['count']==x['closures']
  elif x['closure_status']=='AT_LEAST':assert z['count']>=x['closures']
 checks.append(z)
result=dict(status='PARTIAL',pairing='PASS',packet_and_job_hashes='PASS',eight_pair_physical_scalar_lag='PASS',eight_pair_finalizer='PASS',closure_crosscheck=checks,seconds=time.monotonic()-start,remaining_before_freeze=['complete comparator and synthetic target rehearsal','full exporter and finalizer corruption tests','all boundary and stop checks','seal validation and forecast'])
Path('PREPARATION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='closure_crosscheck'}))
