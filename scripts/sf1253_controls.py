"""Semantic controls before any full-size recovery pilot is generated."""
from sf1253_run import *

def legal_rows(n,s):
 return [list(v)for v in itertools.permutations(range(n))if sum(x!=y for x,y in enumerate(v))<=s]

def signature(T):return tuple(tuple(r)for r in T)

def main():
 clock('stage1_start');compile_engine();rounds=[];faults=[]
 for name in ('ROUNDTRIPS1253','EXHAUSTIVE1253'):
  if (R/(name+'.json')).exists() and not (R/(name+'_INITIAL.json')).exists():dump(name+'_INITIAL',read(R/(name+'.json')))
 for i in range(10):
  s=[2,3,4,8,2][i%5];p,a=plant('EN'if i%2==0 else'FI',1253000100000+i,s)
  assert replay(p,a['key']);r=solve(p,a['key']['B'],10,f'v2_roundtrip{i}',fixed=a['key']['T']);assert r['valid']
  rounds.append(dict(seed=a['seed'],s=s,characters=1027,input_sha256=sha(json.dumps(p,sort_keys=True).encode()),seconds=r['seconds_inclusive']))
  if i<2:
   bad=json.loads(json.dumps(p))
   if i==0:bad['ciphertext'][0][0]=(bad['ciphertext'][0][0]+1)%83;kind='wrong reset emission'
   else:bad['ciphertext'][3][60]=(bad['ciphertext'][3][60]+1)%83;kind='wrong interior emission'
   try:replay(bad,a['key'])
   except AssertionError:pass
   else:raise AssertionError('REPLAY_ACCEPTED_FAULT')
   rr=solve(bad,a['key']['B'],10,f'v2_fault{i}',fixed=a['key']['T']);assert rr['status']=='UNSAT'and not rr['valid']
   faults.append(dict(fault=kind,replay_rejected=True,solver_rejected=True))
 dump('ROUNDTRIPS1253',dict(utc=utc(),rows=rounds,total_characters=10270,faults=faults))
 clock('stage1_reduced_enumeration');rows=[]
 for j,(n,a,s)in enumerate([(6,2,2),(6,2,3),(8,1,2),(8,1,3),(10,1,2),(10,1,3)]):
  allowed=legal_rows(n,s);allkeys=list(itertools.product(allowed,repeat=a))
  for i in range(3):
   rng=random.Random(1253000200000+100*j+i);k=keygen(rng.randrange(10**9),s,n,a)
   pt=[[rng.randrange(a)for _ in range(4+i*2)]for b in range(3)]
   p=dict(n=n,a=a,s=s,q=k['q'],crib=pt,ciphertext=encode(pt,k,n,a),copies=[])
   if i==2:p['ciphertext'][0][-1]=(p['ciphertext'][0][-1]+1)%n
   expected={signature(T)for T in allkeys if encode(pt,dict(B=k['B'],T=T,q=k['q']),n,a)==p['ciphertext']}
   r=solve(p,k['B'],60,f'v2_exhaustive{j}_{i}',enumerate_all=True)
   assert r['status']!='CAPPED';observed=[signature(kk['T'])for kk in r['keys']]
   assert len(set(observed))==len(observed),'DUPLICATE_KEY'
   assert set(observed)==expected,(j,i,len(expected),len(observed))
   rows.append(dict(n=n,a=a,s=s,case=i,keys_enumerated=len(allkeys),solutions=len(expected),seconds=r['seconds_inclusive'],exact_set_agreement=True))
 # The same discovery branches on unknown shared-shuffle rows, with no support cap.
 n=4;a=1;s=2;allowed=legal_rows(n,s);rng=random.Random(1253000299999)
 k=keygen(1253000299999,s,n,a);pt=[[0]*6,[0]*8]
 p=dict(n=n,a=a,s=s,q=k['q'],crib=pt,ciphertext=encode(pt,k,n,a),copies=[])
 expected={(tuple(B),signature(T))for B in itertools.permutations(range(n))for T in itertools.product(allowed,repeat=a)if encode(pt,dict(B=B,T=T,q=k['q']),n,a)==p['ciphertext']}
 r=solve(p,None,60,'v2_unknownB_exhaustive',enumerate_all=True)
 observed=[(tuple(kk['B']),signature(kk['T']))for kk in r['keys']]
 assert r['status']!='CAPPED'and len(observed)==len(set(observed))and set(observed)==expected
 dump('EXHAUSTIVE1253',dict(utc=utc(),rows=rows,total_keys=sum(r['keys_enumerated']for r in rows),all_pass=True,unknown_B=dict(n=4,a=1,s=2,keys_enumerated=24*len(allowed),solutions=len(expected),exact_set_agreement=True),engine=pin(ROOT/'scripts/sf1253_engine.cpp')))
 clock('stage1_complete');checkpoint('semantic controls pass before fresh pilot freeze')

if __name__=='__main__':main()
