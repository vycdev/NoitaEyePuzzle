"""Separate-code accounting, input parsing, physical proof and seal audit."""
import json,hashlib,math,sys,datetime
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/a30_free_naming_993_20261104';G=R/'generated'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def parse(p):
 ts=iter(p.read_text().split());num=lambda:int(next(ts))
 N,A,B,base=[num()for _ in range(4)];cap=float(next(ts));limit,mode,fault,skip=[num()for _ in range(4)]
 dom=[[num()for _ in range(num())]for k in range(4)];fixed=[num()for _ in range(N)];ct=[];crib=[]
 for b in range(B):
  length,c=num(),num();ct.append([num()for _ in range(length)]);crib.append([num()for _ in range(c)])
 assert list(ts)==[]and N==83 and A in[27,30]and base==A and B<=9
 return dict(A=A,cap=cap,dom=dom,fixed=fixed,ct=ct,crib=crib,mode=mode,fault=fault,skip=skip)
def write(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def main():
 from a30fn993_physical import replay
 calls=[json.loads(s)for s in(G/'calls993.jsonl').read_text().splitlines()];lookup={c['name']:c for c in calls};assert len(lookup)==len(calls)
 assert {p.stem for p in(G/'inputs').glob('*.in')}==set(lookup)
 witnesses=characters=mutants=0;statuses={};call_seconds=0;key_sweeps=0
 for c in calls:
  name=c['name'];ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert sha(ip)==c['input_sha256']and sha(op)==c['output_sha256']
  d=parse(ip);hh=[json.loads(s)for s in op.read_text().splitlines()];s=hh.pop();assert len(hh)==s['hits']==c['hits']
  for k in['status','exhaustive','words','nodes','hits']:assert s[k]==c[k]
  if s['exhaustive']:assert s['words']==math.prod(map(len,d['dom']))-(d['fault']==2)
  if d['fault']==1:
   assert not c['verification']and hh and any(sorted(h['q'])!=list(range(83))for h in hh);mutants+=len(hh)
  else:
   for h in hh:
    assert all(v in ds for v,ds in zip(h['w'],d['dom']))
    assert all(v<0 or h['q'][i]==v for i,v in enumerate(d['fixed']))
    assert all(b[:len(cc)]==cc for b,cc in zip(h['text'],d['crib']))
    characters+=replay(c['model'],h['w'],h['q'],h['text'],d['ct'],d['A']);witnesses+=1
  statuses[c['status']]=statuses.get(c['status'],0)+1;call_seconds+=c['wall_seconds'];key_sweeps+=s['words']
 seals=[]
 for p in R.glob('*OUTPUT_SEAL*.json'):
  d=read(p)
  if'inventory_path'in d:
   q=ROOT/d['inventory_path'];assert sha(q)==d['sha256'];d=read(q)
  for name,h in d['outputs'].items():assert sha(G/'outputs'/(name+'.jsonl'))==h
  seals.append(dict(path=p.name,outputs=len(d['outputs']),sha256=sha(p)))
 answers=0
 for p in R.glob('LADDER_INPUT_SEAL_*.json'):
  model=p.stem.removeprefix('LADDER_INPUT_SEAL_');d=read(p);assert sha(G/'inputs'/f'ladder_{model}.json')==d['packets_sha256']
  for i,h in d['answers'].items():assert sha(G/'answers'/f'ladder_{model}_{i}.json')==h;answers+=1
 for p in R.glob('GATE_INPUT_SEAL_*.json'):
  for d in read(p)['records']:
   assert sha(G/'inputs'/d['name'])==d['sha256']
   if'answer_sha256'in d:assert sha(G/'answers'/d['name'])==d['answer_sha256'];answers+=1
 for p in R.glob('*_CALL_INDEX.json'):
  d=read(p);q=ROOT/d['inventory_path'];assert sha(q)==d['sha256'];ix=read(q);assert len(ix)==d['calls']and all(x['name']in lookup for x in ix)
 pins=read(R/'PINS993.json')
 for path,rec in pins['files'].items():assert sha(ROOT/path)==rec['sha256'],path
 for path,rec in read(R/'ADDITIONAL_PINS993.json')['files'].items():assert sha(ROOT/path)==rec['sha256'],path
 for rec in read(R/'A27_BUILD_CONTROLS993.json')['rows']:
  if 'table'in rec:assert sha(G/'tables'/(rec['model']+'_A27.actions'))==rec['table']['sha256']
 build=read(R/'BUILD993.json');assert sha(G/'engine')==build['binary_sha256']
 for t in build['tables']:
  if not t.get('native'):assert sha(G/'tables'/(t['model']+'.actions'))==t['sha256']
 f=read(R/'FREEZE993.json')
 for p,h in f['scripts'].items():assert sha(ROOT/p)==h,('Frozen source changed',p)
 for p,h in read(R/'FREEZE_PUSHED993.json')['documents'].items():assert sha(R/p)==h
 gates=[]
 for item in read(R/'GATE993_RESULT.json')['rows']:
  if not item.get('calls'):continue
  model=item['model'];ix=read(G/f'GATE_{model}_CALL_INDEX.json');grades=[]
  for i in range(4):
   ans=read(G/'answers'/f'gate_{model}_{i}.json');rr=[x for x in ix if x['tag']==f'p{i}'];controls=[x for x in ix if x['tag'].startswith(f'n{i}_')or(x['tag']==f'p{i}'and x['index']!=ans['hidden_index'])]
   clean=len(controls)==1001 and all(lookup[x['name']]['exhaustive']and lookup[x['name']]['hits']==0 for x in controls)
   hh=sorted([h for x in rr for h in[json.loads(s)for s in(G/'outputs'/(x['name']+'.jsonl')).read_text().splitlines()][:-1]],key=lambda h:(h['w'],h['q']))
   correct=sum(a==b for x,y in zip(hh[0]['text'],ans['text'])for a,b in zip(x,y))if hh else 0
   if hh:
    ct=read(G/'inputs'/f'gate_{model}_{i}.json')['ciphertext'];replay(model,hh[0]['w'],hh[0]['q'],hh[0]['text'],ct);replay(model,ans['w'],ans['q'],ans['text'],ct)
   recovered=bool(hh)and correct>=1007 and clean
   assert recovered==item['rows'][i]['recovery']
   grades.append(dict(plant=i,correct=correct,controls_empty=clean,recovered=recovered))
  passed=item['complete']and sum(g['recovered']for g in grades)>=3 and all(g['controls_empty']for g in grades);assert passed==item['passed']
  gates.append(dict(model=model,passed=passed,rows=grades))
 receipt=dict(status='PASS',calls=len(calls),statuses=statuses,valid_physical_witnesses=witnesses,physical_characters=characters,intentionally_invalid_fault_witnesses=mutants,nominal_keyword_visits=key_sweeps,solver_wall_seconds_sum=call_seconds,output_seals=seals,answer_seals=answers,historical_pins=len(pins['files'])+len(read(R/'ADDITIONAL_PINS993.json')['files']),frozen_scripts=len(f['scripts']),gate_audit=gates,original_eye_packet_not_reopened_by_recount=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 write(R/'RECOUNT993.json',receipt);print(json.dumps(receipt,sort_keys=True))
if __name__=='__main__':main()
