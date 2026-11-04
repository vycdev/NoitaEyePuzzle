import sys;sys.dont_write_bytecode=True
"""Separate saved-packet parser and physical-card recount, no search imports."""
from lg1013_common import *
PH=load_module(ROOT/'scripts/fn1004_physical.py','physical_recount')
CL=load_module(ROOT/'scripts/n1x995_physical_cl.py','physical_cl_recount')

def parse(path):
 tok=iter(Path(path).read_text().split());N,A,B=int(next(tok)),int(next(tok)),int(next(tok));cap=float(next(tok));limit,en,arm,seed,profile=[int(next(tok))for _ in range(5)]
 ds=[]
 for _ in range(4):ds.append([int(next(tok))for _ in range(int(next(tok)))])
 fixed=[int(next(tok))for _ in range(N)];cipher=[];crib=[]
 for _ in range(B):
  n,p=int(next(tok)),int(next(tok));cipher.append([int(next(tok))for _ in range(n)]);crib.append([int(next(tok))for _ in range(p)])
 assert not list(tok);return N,A,B,cap,limit,en,arm,ds,fixed,cipher,crib

def tiny_decode(w,q,ct,A,N):
 # Physical inverse rank rotations, separately expressed from the adapter.
 C=[3*a for a in range(A)];physical={C[a]:2*((a+w[1])%A)for a in range(A)}
 left=iter(p for p in range(N)if p not in physical.values())
 for p in range(N):
  if p not in physical:physical[p]=next(left)
 initial=[physical[p]for p in q];bank=[2*a for a in range(A)];other=[p for p in range(N)if p not in bank];moves=[]
 for a in range(A):
  b=(a+w[1])%A
  if not b:m=[(p-1)%N for p in range(N)]
  else:
   inv={}
   for group,step in [(bank,b+w[0]),(other,3*b+w[0])]:
    for j,p in enumerate(group):inv[p]=group[(j-step)%len(group)]
   m=[(inv[p]-1)%N for p in range(N)]
  moves.append(m)
 out=[];reencoded=[]
 for body in ct:
  positions=initial[:];row=[];encoded=[]
  for label in body:
   physicalsite=positions[label];choices=[a for a in range(A)if 2*((a+w[1])%A)==physicalsite]
   assert len(choices)==1;letter=choices[0];row.append(letter);encoded.append(positions.index(2*((letter+w[1])%A)));positions=[moves[letter][p]for p in positions]
  out.append(row);reencoded.append(encoded)
 assert reencoded==ct;return out

def checkpoint(stage,**kw):
 if '--offline' in sys.argv:print(canon(dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),offline_replay=True,**kw)),flush=True)
 else:clock(stage,**kw)

def main():
 checkpoint('stage6_recount_begin');assert(R/'PILOT_OUTPUT_SEAL1013.json').exists();calls=[json.loads(s)for s in(G/'CALLS1013.jsonl').read_text().splitlines()];totalchars=0;witness_count=0;rows=[]
 for rec in calls:
  name=rec['name'];ip=G/f'inputs/{name}.in';op=G/f'outputs/{name}.jsonl';assert sha(ip)==rec['input_sha256']and sha(op)==rec['output_sha256']
  N,A,B,cap,limit,en,arm,ds,fixed,ct,crib=parse(ip);out=[json.loads(s)for s in op.read_text().splitlines()];summary=out[-1]
  assert all(summary[k]==rec[k]for k in ['status','keys','nodes']);witnesses=[h for h in out[:-1]if h['type']=='witness'];assert len(witnesses)==summary['keys']
  for h in witnesses:
   w,q=h['keyword'],h['q'];assert len(q)==N and sorted(q)==list(range(N))and all(v in d for v,d in zip(w,ds))and all(f<0 or f==q[l]for l,f in enumerate(fixed))
   if N==83:
    text=PH.decode('M61_A4',w,q,ct,A);assert text is not None and PH.encrypt('M61_A4',w,q,text,A)==ct
   else:text=tiny_decode(w,q,ct,A,N)
   assert all(t[:len(c)]==c for t,c in zip(text,crib));totalchars+=sum(map(len,text));witness_count+=1
  rows.append(dict(name=name,keys=len(witnesses),status=summary['status'],reencryption_pass=True))
 # Two historical replay streams, separately from the new search call ledger.
 _,_,_,_,_,_,_,_,_,ct,crib=parse(G/'inputs/replay995.in')
 rr=[json.loads(s)for s in(G/'outputs/replay995.jsonl').read_text().splitlines()]
 for h in rr[:-1]:
  text=CL.decode(ct,h['keyword'],h['q']);assert CL.encrypt(text,h['keyword'],h['q'])==ct;assert all(t[:len(c)]==c for t,c in zip(text,crib));witness_count+=1;totalchars+=sum(map(len,text))
 data=iter((G/'inputs/replay1004.in').read_text().split());N,A,B,W=int(next(data)),int(next(data)),int(next(data)),int(next(data));next(data);next(data);next(data)
 for _ in range(2*W):next(data)
 ct=[];cr=[]
 for _ in range(B):
  n,p=int(next(data)),int(next(data));ct.append([int(next(data))for _ in range(n)]);cr.append([int(next(data))for _ in range(p)])
 assert not list(data)
 for h in read(G/'outputs/replay1004.json')['witnesses']:
  assert PH.encrypt('M61_A4',h['word'],h['q'],h['text'],A)==ct;assert all(t[:len(c)]==c for t,c in zip(h['text'],cr));totalchars+=sum(map(len,h['text']));witness_count+=1
 seals=0
 for filename in ['CONTROLS_OUTPUT_SEAL1013.json','BASELINE_CONTROLS_OUTPUT_SEAL1013.json','PILOT_OUTPUT_SEAL1013.json','TRACE_OUTPUT_SEAL1013.json','FINAL_NAMING_VALIDATION_SEAL1013.json']+[p.name for p in [R/'LADDER_OUTPUT_SEAL1013.json',R/'BATCH_CONTROLS_SEAL1013.json',R/'KILL_RESUME_OUTPUT_SEAL1013.json',R/'PRICE_OUTPUT_SEAL1013.json',R/'GATE_OUTPUT_SEAL1013.json']if p.exists()]:
  for rec in read(R/filename)['outputs']:
   assert sha(G/f'outputs/{rec["name"]}.jsonl')==rec['sha256'];seals+=1
 pilot=read(R/'PILOT1013.json');grades=[]
 for r in pilot['rows']:
  ans=read(G/f'answers/pilot{r["plant"]}.json');_,A,_,_,_,_,_,_,_,ct,cr=parse(G/f'inputs/pilot_p{r["plant"]}_a{r["arm"]}.in');raw=[json.loads(s)for s in(G/f'outputs/pilot_p{r["plant"]}_a{r["arm"]}.jsonl').read_text().splitlines()]
  found=False
  for h in raw[:-1]:
   if h['type']!='witness':continue
   t=PH.decode('M61_A4',h['keyword'],h['q'],ct,A);found|=t==ans['text']
  assert found==r['truth_found'];grades.append(dict(plant=r['plant'],arm=r['arm'],truth_found=found))
 gatefiles=[p for p in [R/'GATE1013.md',R/'EYE_RUN1013.md']if p.exists()]
 # Protocol absence and zero call classifications are checked independently.
 assert all(r['name'].startswith(('gate_','eye_','control_','price_','ladder_','pilot_','trace_','verify_'))for r in calls)
 ladder_rows=[]
 if(R/'LADDER1013.json').exists():
  for cell in read(R/'LADDER1013.json')['cells']:
   for verdict in cell['calls']:
    if verdict['status'].startswith('NOT_'):continue
    name=verdict['name'];N,A,B,cap,limit,en,arm,ds,fixed,ct,cr=parse(G/f'inputs/{name}.in');raw=[json.loads(z)for z in(G/f'outputs/{name}.jsonl').read_text().splitlines()];summary=raw[-1]
    assert summary['status']==verdict['status']and summary['keys']==verdict['keys']
    if verdict['kind']=='plant':
     ans=read(G/f'answers/ladder_A{A}_p{verdict["plant"]}.json');hs=[h for h in raw[:-1]if h['type']=='witness'];t=PH.decode('M61_A4',hs[0]['keyword'],hs[0]['q'],ct,A)if hs else None;correct=sum(x==y for a,b in zip(t,ans['text'])for x,y in zip(a,b))if t else 0
     cert=t is not None and all(j==0 for a,b in zip(t,ans['text'])for j,(x,y)in enumerate(zip(a,b))if x!=y)
     assert verdict['pass_owner']==(correct>=1007 and cert)
    else:assert verdict['negative_pass']==(summary['status']=='EMPTY'and summary['keys']==0)
    rec=next(s for s in calls if s['name']==name);assert sha(G/f'outputs/{name}.jsonl')==rec['output_sha256'];ladder_rows.append(dict(name=name,status=verdict['status'],kind=verdict['kind'],verdict_agrees=True))
 gate_verdicts=[]
 if(R/'GATE_RESULTS1013.json').exists():
  for g in read(R/'GATE_RESULTS1013.json')['grades']:
   passed=0
   for positive in g['positives']:
    if positive['status'].startswith('NOT_')if 'status'in positive else False:continue
    name=f'gate_A{g["A"]}_p{positive["plant"]}_plant';N,A,B,cap,limit,en,arm,ds,fixed,ct,cr=parse(G/f'inputs/{name}.in');raw=[json.loads(z)for z in(G/f'outputs/{name}.jsonl').read_text().splitlines()];hs=[h for h in raw[:-1]if h['type']=='witness'];ans=read(G/f'answers/gate_A{A}_p{positive["plant"]}.json');text=PH.decode('M61_A4',hs[0]['keyword'],hs[0]['q'],ct,A)if hs else None;correct=sum(x==y for a,b in zip(text,ans['text'])for x,y in zip(a,b))if text else 0;cert=text is not None and all(j==0 for a,b in zip(text,ans['text'])for j,(x,y)in enumerate(zip(a,b))if x!=y);ok=correct>=1007 and cert;assert ok==positive['pass_owner'];passed+=ok
   negatives=[r for r in g['calls']if r['kind']!='plant'];expect=passed>=3 and all(r['status']=='EMPTY'and r.get('keys')==0 for r in negatives);assert expect==(g['verdict']=='PASS');gate_verdicts.append(dict(A=g['A'],verdict=g['verdict'],positive_passes=passed,agrees=True))
 if(R/'EYE_OUTPUT_SEAL1013.json').exists():
  es=read(R/'EYE_OUTPUT_SEAL1013.json');assert sha(es['path'])==es['sha256']
  for rec in read(es['path'])['outputs']:assert sha(G/f'outputs/{rec["name"]}.jsonl')==rec['sha256'];seals+=1
 pins=0
 for p in read(R/'PINS1013.json')['files']:
  if p.get('hash_only'):continue
  path=Path(p['path']);path=path if path.is_absolute()else ROOT/path;assert sha(path)==p['sha256'];pins+=1
 write((G/('recount_replay_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S')+'.json')if '--offline'in sys.argv else R/'RECOUNT1013.json'),dict(status='PASS',new_calls=len(calls),historical_replays=2,total_calls=len(calls)+2,witness_records=witness_count,physically_reencrypted_characters=totalchars,output_seal_entries=seals,historical_non_Eye_pins_unchanged=pins,gate_calls=sum(r['name'].startswith('gate_')for r in calls),Eye_calls=sum(r['name'].startswith('eye_')and'_parent_'in r['name']for r in calls),Eye_parent_null_calls=sum(r['name'].startswith('eye_')and'_null'in r['name']for r in calls),Eye_keys=sum(r['keys']for r in calls if r['name'].startswith('eye_')and'_parent_'in r['name']),Eye_caps=sum(r['status']=='UNKNOWN'for r in calls if r['name'].startswith('eye_')),grades=grades,gate_verdicts=gate_verdicts,ladder_verdicts=ladder_rows,synthetic_structural_null_calls=sum('_null'in r['name']for r in calls),calls=rows,procedural_separation='Separate code/parser/physical formulas; same executor. No search or campaign imports.'))
 checkpoint('stage6_recount_complete',calls=len(calls)+2,witness_records=witness_count)
if __name__=='__main__':main()
