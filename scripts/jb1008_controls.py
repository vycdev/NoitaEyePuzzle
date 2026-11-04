import sys;sys.dont_write_bytecode=True
from jb1008_search import *
def oracle(A,ct,crib,dom,fixed,e,orth):
 labels=[y for y in range(83)if fixed[y]<0];sites=sorted(set(range(83))-set(fixed));out=set()
 for w in itertools.product(*dom):
  for tail in itertools.permutations(sites):
   q=fixed[:]
   for y,p in zip(labels,tail):q[y]=p
   pt=decode('M61_A4',w,q,ct,A)
   if pt is None:continue
   cc=corrections(pt,crib,A,orth)
   if all(sum(x[4]for x in cc if x[0]==b)<=e for b in range(len(ct))):out.add((tuple(w),tuple(q),tuple(map(tuple,pt)),tuple(map(tuple,cc))))
 return out

def main():
 clock('stage2_controls_before');tiny=[];exact=[];faults=[]
 for i in range(16):
  A=[27,30][i%2];e=1+(i//2)%2;rng=random.Random(1008000000+i);dom=[[0,1],[0,1],[0],[0]];w=[rng.choice(d)for d in dom];q=list(range(83));rng.shuffle(q);fixed=q[:]
  for y in rng.sample(range(83),4):fixed[y]=-1
  pt=[[rng.randrange(A)for _ in range(9+b)]for b in range(3)];pt[1][:2]=pt[0][:2]
  pt[2][0]=ABC[A].index('w');ct=encrypt('M61_A4',w,q,pt,A);crib=[r[:6]for r in pt]
  for b in range(2):
   for t in range(e):crib[b][t]=rng.choice([a for a in range(A)if cost(pt[b][t],a,A,True)])
  crib[2][0]=ABC[A].index('v')
  a,ha=call(f'R4_Cpaid_old_{i}',A,ct,crib,e=e,orth=True,fixed=fixed,domains=dom,mode=1,old=True)
  b,hb=call(f'R4_Cpaid_new_{i}',A,ct,crib,e=e,orth=True,fixed=fixed,domains=dom,mode=1)
  brute=oracle(A,ct,crib,dom,fixed,e,True)
  assert a['exhaustive']and b['exhaustive']and keyset(ha)==keyset(hb)==brute,(i,len(ha),len(hb),len(brute))
  tiny.append(dict(case=i,A=A,e=e,nominal_keys=96,witnesses=len(hb),old_new_bruteforce_equal=True,set_sha256=digest(sorted(brute))))
 for i in range(20):
  A=[27,30][i%2];rng=random.Random(1008010000+i);dom=[[0,1],[0,1],[0],[0]];w=[rng.choice(d)for d in dom];q=list(range(83));rng.shuffle(q);fixed=q[:]
  for y in rng.sample(range(83),3):fixed[y]=-1
  pt=[[rng.randrange(A)for _ in range(8+b)]for b in range(3)];ct=encrypt('M61_A4',w,q,pt,A);crib=[r[:i%6]for r in pt]
  a,ha=call(f'R4_Czero_old_{i}',A,ct,crib,fixed=fixed,domains=dom,mode=1,old=True)
  b,hb=call(f'R4_Czero_new_{i}',A,ct,crib,fixed=fixed,domains=dom,mode=1)
  assert a['exhaustive']and b['exhaustive']and keyset(ha)==keyset(hb)
  assert ha==hb,(i,'witness order/bytes')
  exact.append(dict(case=i,A=A,witnesses=len(hb),witness_records_identical=True))
 # Over-counting one violated span twice drops a valid single-error completion.
 q=list(range(83));dom=[[0]]*4;w=[0]*4;A=27;rng=random.Random(1008020000)
 pt=[[rng.randrange(A)for _ in range(30)]];ct=encrypt('M61_A4',w,q,pt,A);crib=[pt[0][:]];crib[0][10]=(crib[0][10]+1)%A
 s,h=call('R4_Fbound_good',A,ct,crib,e=1,orth=True,domains=dom,fixed=q)
 z,zh=call('R4_Fbound_bad',A,ct,crib,e=1,orth=True,domains=dom,fixed=q,fault=6,verify=False)
 assert h and z['exhaustive']and not zh 
 faults.append(dict(fault='joint cardinality off by one',caught=True,good=len(h),bad=len(zh)))
 # A shared first error must also consume the descendant body's allowance.
 pt=[[0,3,4,5,6,7],[0,3,8,9,10,11]];ct=encrypt('M61_A4',w,q,pt,A);crib=[r[:2]for r in pt];crib[0][0]=crib[1][0]=1;crib[1][1]=2
 s,h=call('R4_Finherit_good',A,ct,crib,e=1,orth=True,domains=dom,fixed=q)
 z,zh=call('R4_Finherit_bad',A,ct,crib,e=1,orth=True,domains=dom,fixed=q,fault=2,verify=False)
 assert not h and zh and any(sum(c[4]for c in corrections(x['text'],crib,A,True)if c[0]==1)>1 for x in zh)
 faults.append(dict(fault='ignore inherited opening paid error',caught=True,good=len(h),bad=len(zh)))
 # An assumption-free refutation for a wrong action word cannot be reused
 # after consulted rows change. Fixed naming makes the witness decisive.
 scope=None
 for trial in range(20):
  rng=random.Random(1008021000+trial);w=[1,0,0,0];dom=[[0,1],[0],[0],[0]]
  pt=[[rng.randrange(27)for _ in range(5)]];ct=encrypt('M61_A4',w,q,pt,27);crib=[pt[0][:]]
  crib[0][2]=(crib[0][2]+1)%27
  s,h=call(f'R4_Fscope_good_{trial}',27,ct,crib,e=1,orth=True,domains=dom,fixed=q)
  z,zh=call(f'R4_Fscope_bad_{trial}',27,ct,crib,e=1,orth=True,domains=dom,fixed=q,fault=5,verify=False)
  if h and not zh and z['joint_reuses']:
   scope=dict(fault='core reused outside consulted action-row scope',caught=True,trial=trial,good=len(h),bad=len(zh),bad_reuses=z['joint_reuses']);break
 assert scope is not None,'scope fault must actually change a complete answer set'
 faults.append(scope)
 # Positive reuse: only action row 0 was consulted and that row is identical
 # across these two keywords. Rows that change are outside the proof scope.
 dom=[[0,1],[0],[0],[0]];q=list(range(83));pt=[[0,3]]
 ct=encrypt('M61_A4',[0,0,0,0],q,pt,27);crib=[[0,4]]
 reused,rh=call('R4_Core_reuse_scoped',27,ct,crib,e=0,orth=True,domains=dom,fixed=q)
 assert reused['status']=='EMPTY'and reused['joint_reuses']>0
 # Every valid witness, including fault output that still re-encrypts, is checked
 # again by the recount; invalid paid budgets receive no solver credit.
 write(R/'CONTROLS1008.json',dict(reduced_complete_sets=tiny,e0_replays=exact,injected_faults=faults,scoped_positive_core_reuse=reused['joint_reuses'],physical_encrypter='scripts/tol1001_physical.py; imports no action adapter',complete_sets=len(tiny),exact_replays=len(exact),faults_caught=len(faults),all_valid_witnesses_reencrypted=True))
 clock('stage2_controls_checkpoint',complete_sets=len(tiny),e0=20,faults=3)
if __name__=='__main__':main()
