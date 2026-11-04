"""Finite complete-key puzzle oracles and exact-engine compatibility."""
from tol1001_common import *
from tol1001_search import *
from tol1001_physical import encrypt

def oracle(model,A,ct,crib,dom,fixed,e,orth):
 labels=[y for y in range(83)if fixed[y]<0];sites=sorted(set(range(83))-set(fixed));out=set()
 for w in itertools.product(*dom):
  for tail in itertools.permutations(sites):
   q=fixed[:]
   for y,p in zip(labels,tail):q[y]=p
   pt=decode(model,w,q,ct,A)
   if pt is None:continue
   cc=corrections(pt,crib,A,orth)
   if all(sum(x[4]for x in cc if x[0]==b)<=e for b in range(len(ct))):out.add((tuple(w),tuple(q),tuple(map(tuple,pt)),tuple(map(tuple,cc))))
 return out

def main():
 clock('stage1_controls_before');exact=[];tiny=[];faults=[];chars=0
 for i in range(20):
  A=[27,30][i%2];model=['M61_A4','M61_A1'][(i//2)%2];rng=random.Random(1001000000+i)
  dom=[[0,1],[0,1],[0],[0]];w=[rng.choice(d)for d in dom];q=list(range(83));rng.shuffle(q);fixed=q[:]
  for y in rng.sample(range(83),3):fixed[y]=-1
  pt=[[rng.randrange(A)for _ in range(8+b)]for b in range(3)];ct=encrypt(model,w,q,pt,A);crib=[b[:i%5]for b in pt]
  a,ha=call(f'C0_old_{i}',model,A,ct,crib,fixed=fixed,domains=dom,mode=1,limit=10000,exact=True)
  b,hb=call(f'C0_new_{i}',model,A,ct,crib,fixed=fixed,domains=dom,mode=1,limit=10000)
  assert ha==hb and (G/'outputs'/f'C0_old_{i}.jsonl').read_bytes().splitlines()[:-1]==(G/'outputs'/f'C0_new_{i}.jsonl').read_bytes().splitlines()[:-1]
  for k in ['words','nodes','branches','prefix_rejected','hits','legal_keywords','exhaustive','status']:assert a[k]==b[k],(i,k)
  exact.append(dict(case=i,A=A,model=model,witnesses=len(ha),witness_bytes_equal=True,nonclock_summary_equal=True))
 for i in range(12):
  A=[27,30][i%2];model=['M61_A4','M61_A1'][(i//2)%2];e=1+i%3;rng=random.Random(1001010000+i)
  dom=[[0,1],[0,1],[0],[0]];w=[rng.choice(d)for d in dom];q=list(range(83));rng.shuffle(q);fixed=q[:]
  for y in rng.sample(range(83),3):fixed[y]=-1
  pt=[[rng.randrange(A)for _ in range(8+b)]for b in range(3)];ct=encrypt(model,w,q,pt,A);crib=[b[:5]for b in pt]
  for t in range(e):crib[0][t]=(crib[0][t]+1)%A
  # Include one free orthographic alternative separately from paid errors.
  crib[1][0]=ABC[A].index('v');pt[1][0]=ABC[A].index('w');ct=encrypt(model,w,q,pt,A)
  expected=oracle(model,A,ct,crib,dom,fixed,e,True)
  s,hs=call(f'C1_oracle_{i}',model,A,ct,crib,e=e,orth=True,fixed=fixed,domains=dom,mode=1,limit=10000)
  assert s['exhaustive']and keyset(hs)==expected,(i,len(hs),len(expected))
  tiny.append(dict(case=i,A=A,model=model,e=e,nominal_keys=24,keys_and_corrections_equal=True,witnesses=len(hs),set_sha256=digest(sorted(expected))))
 # Three actual engine fault injections, all caught by separate physical/budget/set checks.
 model='M61_A4';A=27;dom=[[0],[0],[0],[0]];q=list(range(83));w=[0]*4;pt=[[0,1,2,3,4,5]];ct=encrypt(model,w,q,pt,A)
 s,h=call('F0_good',model,A,ct,pt,domains=dom,fixed=q)
 z,_=call('F0_drop',model,A,ct,pt,domains=dom,fixed=q,fault=2,skip=0)
 assert s['hits']and not z['hits'];faults.append('omitted action keyword')
 crib=[[1,2,3,4,5,6]]
 z,hs=call('F1_budget',model,A,ct,crib,e=1,orth=True,domains=dom,fixed=q,fault=3,verify=False)
 assert hs and any(sum(c[4]for c in corrections(x['text'],crib,A,True))>1 for x in hs);faults.append('ignored paid error cost')
 z,hs=call('F2_naming_r2',model,A,[[0],[1]],[[0],[0]],e=0,orth=False,domains=dom,fault=1,limit=10,verify=False)
 assert any(sorted(h['q'])!=list(range(83))for h in hs);faults.append('nonbijective card naming')
 write(R/'CONTROLS1001.json',dict(exact_cases=exact,reduced_sets=tiny,injected_faults_caught=faults,all_valid_witnesses_independently_reencrypted=True,oracle_nominal_keys=288,fault_setup_correction='Original F2 e1 allowed distinct legal letters and did not force collision; r2 e0 forces the intended duplicate initial card binding; engine unchanged.'))
 clock('stage1_checkpoint',exact_cases=20,reduced_sets=12,faults=3)
if __name__=='__main__':main()
