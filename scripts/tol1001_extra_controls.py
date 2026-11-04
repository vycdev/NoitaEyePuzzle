"""Check exactly1-3 paid mistakes and inherited shared-opening cost totals."""
from tol1001_controls import oracle
from tol1001_search import *
from tol1001_physical import encrypt

def main():
 clock('stage1_supplement_before');rows=[]
 for i in range(12):
  A=[27,30][i%2];model=['M61_A4','M61_A1'][(i//2)%2];e=1+i%3;rng=random.Random(1001011000+i);dom=[[0,1],[0,1],[0],[0]];w=[rng.choice(d)for d in dom];q=list(range(83));rng.shuffle(q);fixed=q[:]
  for y in rng.sample(range(83),3):fixed[y]=-1
  pt=[[rng.randrange(A)for _ in range(8+b)]for b in range(3)];ct=encrypt(model,w,q,pt,A);crib=[b[:5]for b in pt]
  for t in range(e):crib[0][t]=rng.choice([a for a in range(A)if cost(a,pt[0][t],A,True)==1])
  assert sum(cost(x,y,A,True)for x,y in zip(crib[0],pt[0]))==e
  expected=oracle(model,A,ct,crib,dom,fixed,e,True);s,hs=call(f'C1_paid_{i}',model,A,ct,crib,e=e,orth=True,fixed=fixed,domains=dom,mode=1,limit=10000)
  assert s['exhaustive']and keyset(hs)==expected
  rows.append(dict(case=i,A=A,model=model,exact_paid_errors=e,complete_key_and_correction_sets_equal=True,witnesses=len(hs),set_sha256=digest(sorted(expected))))
 shared=[]
 for A in [27,30]:
  q=list(range(83));w=[0]*4;pt=[[0,1,2,3,4,5,b+6]for b in range(3)];ct=encrypt('M61_A4',w,q,pt,A);crib=[b[:4]for b in pt]
  for b in crib:b[1]=2
  s,hs=call(f'C2_shared_{A}','M61_A4',A,ct,crib,e=1,orth=True,fixed=q,domains=[[0]]*4,mode=1)
  assert hs and all(h['errors']==[1,1,1]for h in hs)
  shared.append(dict(A=A,forced_shared_position=1,canonical_paid_errors=1,inherited_path_totals=[1,1,1],pass_budget=1))
 write(R/'EXTRA_CONTROLS1001.json',dict(paid_reduced_sets=rows,shared_opening=shared,nominal_bruteforce_keys=288,all_witnesses_reencrypted=True));clock('stage1_supplement_checkpoint',paid_sets=12,shared_controls=2)
if __name__=='__main__':main()
