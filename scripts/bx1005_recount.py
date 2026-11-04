"""Separate serialized-call recount; physical replay imports no search tables."""
from bx1005_common import *
from bx1005_physical_cl import encrypt as physical_cl
from bx1005_physical_a27 import encrypt as physical27
from bx1005_physical_a30 import encrypt as physical30

def main():
 clock('stage7_recount_begin');calls=[json.loads(l)for l in (R/'CALLS1005.jsonl').read_text().splitlines()];seen=set();rows=[];characters=0;witnesses=0
 bridge_sha=sha(G/'bridge');sparse_sha=sha(G/'middle_sparse')
 for s in calls:
  name=s['name'];assert name not in seen;seen.add(name);ip=G/f'inputs/{name}.in';op=G/f'outputs/{name}.jsonl'
  assert sha(ip)==s['input_sha256']and sha(op)==s['output_sha256']
  p,ex=parse(ip);raw=[json.loads(x)for x in op.read_text().splitlines()];hs,last=raw[:-1],raw[-1]
  assert all(last.get(k)==v for k,v in s.items()if k in last);assert last['hits']==len(hs)
  pairs=[];sparse=[]
  if ex:
   anchor,start,end,np=map(int,ex[:4]);pairs=[list(map(int,ex[4+j:9+j]))for j in range(0,5*np,5)];tail=list(map(int,ex[4+5*np:]))
   if s['engine_sha256']==bridge_sha:
    meet=tail.pop(0);assert 0<=meet<=start
   if tail:
    ns=tail.pop(0);assert len(tail)==3*ns;sparse=[tail[j:j+3]for j in range(0,len(tail),3)]
  for h in hs:
   assert len(h['w'])==4 and all(v in d for v,d in zip(h['w'],p['domains']))
   assert sorted(h['q'])==list(range(p['N']))
   assert all(v<0 or h['q'][y]==v for y,v in enumerate(p['fixed']))
   assert all(t[:len(cr)]==cr for t,cr in zip(h['text'],p['crib']))
   assert all(h['text'][b][ss:ss+n]==h['text'][c][t:t+n]for b,ss,c,t,n in pairs)
   assert all(h['text'][b][j]==a for b,j,a in sparse)
   if s['table']not in [None,'-']:
    actual=physical27('M61_A4',h['w'],h['q'],h['text'])if p['A']==27 else physical30('M61_A4',h['w'],h['q'],h['text'],p['A'])
   else:actual=physical_cl(h['text'],h['w'],h['q'],p['N'],p['A'])
   assert actual==p['ct'];characters+=sum(map(len,h['text']));witnesses+=1
  rows.append(dict(name=name,status=last['status'],witnesses=len(hs),nodes=last['nodes'],input_sha256=sha(ip),output_sha256=sha(op)))
 for pin in read(R/'PINS1005.json')['rows']:assert sha(pin['path'])==pin['sha256'],pin['path']
 if (R/'PILOT_FREEZE1005.json').exists():
  f=read(R/'PILOT_FREEZE1005.json');assert f['solver_source_sha256']==sha(ROOT/'scripts/bx1005_engine.cpp')and f['solver_binary_sha256']==bridge_sha
  assert f['proof_sha256']==sha(R/'BRIDGE_SPEC1005.md')
 sealrows=[]
 for p in sorted(R.glob('*SEAL*.json')):
  obj=read(p)
  for r in obj['outputs']:
   q=G/f'outputs/{r["name"]}.jsonl';assert sha(q)==r['sha256'];sealrows.append(r['name'])
 # Numerical overlap uses actual owned-child intervals; absent early interval
 # fields are reconstructed conservatively from saved packet/output mtimes.
 intervals=[]
 for s in calls:
  a=s.get('started_ns',(G/f'inputs/{s["name"]}.in').stat().st_mtime_ns)
  b=s.get('ended_ns',(G/f'outputs/{s["name"]}.jsonl').stat().st_mtime_ns)
  intervals.append((a,b))
 union=0;left=right=0
 for a,b in sorted(intervals):
  if a>right:union+=max(0,right-left);left,right=a,b
  else:right=max(right,b)
 union+=max(0,right-left)
 overlap=max(0,(sum(b-a for a,b in intervals)-union)/1e9)
 elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
 write(R/'RECOUNT1005.json',dict(passed=True,calls=len(calls),physical_witnesses=witnesses,physical_characters=characters,sealed_outputs=len(sealrows),pins_unchanged=True,solver_frozen_unchanged=True,rows=rows,awake_seconds=elapsed,numerical_overlap_seconds=overlap,conservative_machine_seconds=elapsed+overlap+60,accounting='All elapsed plus actual numerical child overlap plus60s compiler/controller reserve',independence_limit='Separate physical code by same executor; historical pilots are known-answer development, not blind validation.'))
 clock('stage7_recount_complete',calls=len(calls),witnesses=witnesses,characters=characters)
if __name__=='__main__':main()
