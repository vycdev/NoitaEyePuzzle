"""Separate input/output parser and physical recount of every step1001 call."""
from tol1001_common import *
from tol1001_physical import replay

def parse_input(p,exact):
 z=iter(p.read_text().split());N,A,B,base=map(int,[next(z)for _ in range(4)]);cap=float(next(z));limit,mode,fault,skip=map(int,[next(z)for _ in range(4)]);e,orth=(0,0)if exact else(int(next(z)),int(next(z)))
 dom=[]
 for k in range(4):dom.append([int(next(z))for _ in range(int(next(z)))])
 fixed=[int(next(z))for _ in range(N)];ct=[];crib=[]
 for b in range(B):
  n,c=int(next(z)),int(next(z));ct.append([int(next(z))for _ in range(n)]);crib.append([int(next(z))for _ in range(c)])
 assert list(z)==[];return dict(N=N,A=A,B=B,cap=cap,limit=limit,mode=mode,fault=fault,skip=skip,e=e,orth=orth,dom=dom,fixed=fixed,ct=ct,crib=crib)

def independent_cost(expected,actual,A,orth):
 alpha='abcdefghijklmnopqrstuvwxyz '+'' if A==27 else'abcdefghijklmnopqrstuvwxyzäöå '
 if expected==actual:return 0
 groups=['vw','ck']+(['aäå','oö']if A==30 else[])
 return int(not orth or not any(alpha[expected]in g and alpha[actual]in g for g in groups))

def main():
 clock('stage5_recount_before');rows=[json.loads(s)for s in(G/'calls1001.jsonl').read_text().splitlines()];assert len({s['name']for s in rows})==len(rows)
 counts=collections.Counter();valid=0;fault_witnesses=0;characters=0;paid=0;free=0
 for i,s in enumerate(rows):
  ip=G/'inputs'/(s['name']+'.in');op=G/'outputs'/(s['name']+'.jsonl');assert sha(ip)==s['input_sha256']and sha(op)==s['output_sha256'];d=parse_input(ip,s['exact']);records=[json.loads(x)for x in op.read_text().splitlines()];native=records[-1];hs=records[:-1]
  assert len(hs)==native['hits']==s['hits']
  for k,v in native.items():
   if k!='seconds':assert s[k]==v,(s['name'],k)
  if s['exhaustive']:assert s['words']==math.prod(map(len,d['dom']))-(d['fault']==2)
  counts[s['name'].split('_')[0]]+=1
  for h in hs:
   if d['fault']:
    fault_witnesses+=1;continue
   assert sorted(h['q'])==list(range(83))and all(w in domain for w,domain in zip(h['w'],d['dom']))and all(f<0 or f==q for f,q in zip(d['fixed'],h['q']))
   characters+=replay(s['model'],h['w'],h['q'],h['text'],d['ct'],d['A']);cc=[]
   for b,c in enumerate(d['crib']):
    total=0
    for t,expected in enumerate(c):
     actual=h['text'][b][t];n=independent_cost(expected,actual,d['A'],d['orth']);total+=n
     if actual!=expected:cc.append([b,t,expected,actual,n]);paid+=n;free+=1-n
    assert total<=d['e']
   if d['e']or d['orth']:assert cc==h['corrections']
   valid+=1
  if(i+1)%2500==0:print('recount',i+1,'/',len(rows),flush=True)
 generated_outputs={p.stem for p in(G/'outputs').glob('*.jsonl')};assert generated_outputs=={s['name']for s in rows}|{'pin27','pin30'}
 correction=read(R/'IMPLEMENTATION_AUDIT1001.json')
 write(R/'RECOUNT1001.json',dict(status='PASS',ledger_calls=len(rows),stage0_replay_invocations=correction['stage0_actual_replay_invocations'],total_native_search_invocations=len(rows)+correction['stage0_actual_replay_invocations'],stage_counts=dict(counts),valid_witnesses=valid,intentional_fault_witnesses=fault_witnesses,physical_characters=characters,paid_correction_coordinates=paid,free_correction_coordinates=free,caps=sum(not s['exhaustive']for s in rows),serial_wall_seconds=sum(s['wall_seconds']for s in rows),child_cpu_seconds=sum(s['cpu_seconds']for s in rows),all_input_output_hashes_and_call_counts_pass=True))
 clock('stage5_recount_checkpoint',calls=len(rows),witnesses=valid)
if __name__=='__main__':main()
