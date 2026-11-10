from cr1257_solver import *
load_defs('scripts/oc1251_closure.py',{'closure'})
closure=__import__('cr1257_common').closure
def run():
 clock('stage1_correctness_before');rng=random.Random(1257001);checks=[]
 for case in range(20):
  lens=[4,4,4];n=4;ct=[[rng.randrange(n)for _ in range(4)]for _ in lens]
  ws=[dict(id=k,i=i,s=s,j=j,t=t,n=nn)for k,(i,s,j,t,nn)in enumerate([(0,1,1,1,2),(1,1,2,1,2),(0,2,2,0,2)])]
  inst=Instance(ct,ws,[],lens,n);na=len(inst.atoms);truth={}
  for bits in range(1<<na):
   removed={a for a in range(na)if bits>>a&1};a=inst.oracle(removed,0);b=inst.oracle(removed,2)
   for mode,out in ((0,a),(2,b)):
    for core in out['cores']:
     probe=inst.oracle(only=set(core),mode=mode);assert probe['cores'],('UNSOUND_SUPPORT',case,mode,core)
   cl=not a['cores'];co=False
   if not b['cores']:
    co=__import__('cr1257_exact').brute_commute(__import__('cr1257_exact').canonical(b['maps']),n)
   truth[bits]=(cl,co)
  for drops,kind in itertools.product((False,True),('close','comm')):
   best=999
   for bits,valid in truth.items():
    if not valid[kind=='comm']:continue
    if drops:
     # Exact cost of producing this removed subset: each full window can
     # be dropped once, otherwise every removed cell is a split.
     cost=0;off=0
     for w in ws:
      q=sum(bool(bits>>(off+k)&1)for k in range(w['n']));cost+=min(q,1)if q==w['n']else q;off+=w['n']
    else:cost=bits.bit_count()
    best=min(best,cost)
   got=inst.solve(kind,drops,cap=15,extension_cap=2);assert got['status']=='EXACT'and got['cost']==best,(case,kind,drops,best,compact(got));checks.append(dict(case=case,kind=kind,drops=drops,optimum=best))
  if case%5==4:clock('stage1_tiny_checkpoint',cases=case+1)
 # Full-size independent upstream comparisons, incl transitive and punctured runs.
 ws,c=geometry();ct=eye();full=[]
 for case in range(60):
  ww=[w for w in ws if rng.random()<.35];inst=Instance(ct,ww,c['U']['background']);removed={a for a in range(len(inst.atoms))if rng.random()<.07};runs=inst.runs(removed)
  a=inst.oracle(removed,0);b=closure(ct,runs,c['U']['background']);assert a['close']==b['survives']
  a=inst.oracle(removed,2);b=closed_maps(ct,runs,c['U']['background']);assert a['close']==b['survives']
  if a['close']:
   assert sorted((m['i'],m['s'],m['j'],m['t'],m['n'],sorted(m['arrows']))for m in a['maps'])==sorted((m['i'],m['s'],m['j'],m['t'],m['n'],sorted(m['arrows']))for m in b['classes'])
   assert a['failed_squares']==squares(b['classes'])['failed']
  for core in a['cores'][:5]:assert inst.oracle(only=set(core),mode=2)['cores']
  full.append(dict(case=case,close=a['close'],cores=len(a['cores'])))
 dump('CORRECTNESS',dict(tiny_cases=20,exhaustive_subsets=1280,optimisations=checks,full_size_comparisons=full,all_passed=True))
 clock('stage1_correctness_complete',optimisations=len(checks),full_comparisons=len(full))
if __name__=='__main__':run()
