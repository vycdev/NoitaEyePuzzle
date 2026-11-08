"""Time-scaled wider LP step set {1,2,3}; no Eye run."""
from mf1188_common import *
from mf1188_controls import tiny,brute
from mf1188_stage1 import produce,spec_for,grade,admit
from mf1188_stage2 import classify
END=START+dt.timedelta(seconds=12240)
def main():
 clock('ternary_start');look=read(R/'LOOKAHEAD_FREEZE1188.json')['L'];m=host('LP')|dict(K=3)
 write(R/'TERNARY_FREEZE1188.json',dict(before_new_cases=True,steps=[1,2,3],binary=pin(active_binary()),L=look,plant_seeds=[1188100002,1188100003],books=[v['book'] for v in read(R/'SOURCES1188.json')['books'][2:4]],iid_seeds=list(range(1188601000,1188601008)),cap=60,rows=12,worst_case_solver_seconds=720,reduced_cases=4,rule='Same exact engine, req/h domains now three-valued. Four complete reduced keysets versus independent key enumerator, full supplied key, NH24/R on both new exposed plants, then8iidfirst-death calls. No ternary Eye or gate. Every incomplete call must identify the hard remaining-time blocker.'))
 rr=[]
 for i in range(4):
  seed=1188001000+i;tm=tiny(seed,3);rng=random.Random(seed);sig=list(range(5));rng.shuffle(sig);h=[rng.randrange(3) for _ in range(3)];pt=[[rng.randrange(3) for _ in range(n)] for n in (51,53,55)];ct=encode(tm,pt,sig,h);expected=brute(tm,ct);r=call(dict(model=tm,ct=ct,enumerate=True,lookahead=look),30,f'ternary_control_{i}');assert set(read(ROOT/r['output']['path'])['keysets'])==expected;rr.append(dict(case=i,keys=len(expected),result=r))
 rng=random.Random(1188001100);sig=list(range(83));rng.shuffle(sig);h=[rng.randrange(3) for _ in range(27)];pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=encode(m,pt,sig,h);r=call(dict(model=m,ct=ct,sigma=sig,h=h,lookahead=look),30,'ternary_fullkey');assert r['status']=='SAT' and read(ROOT/r['output']['path'])['plaintext']==pt
 write(R/'TERNARY_CONTROLS1188.json',dict(status='PASS',reduced=rr,supplied_key_correct=1027,fullkey=r))
 books=read(R/'SOURCES1188.json')['books'];pp=[];rows=[]
 for i in range(2):pp.append(produce(1188100002+i,books[2+i]['book'],f'ternary_dev_{i}',3))
 write(R/'TERNARY_INPUT_SEAL1188.json',dict(packets=pp,before_solving=True))
 for rung in ('NH24','R'):
  for i,p in enumerate(pp):
   if not admit(1,60,f'ternary_{rung}_{i}',deadline=END):r=dict(status='NOT_RUN_TIME_LIMIT',reason='No full60s call fits204min research boundary with final QA reserve.')
   else:
    a=read(ROOT/p['answer']['path']);r=call(spec_for(a,rung),60,f'ternary_{i}_{rung}');r['grade']=grade(r,a)
   rows.append(dict(case=i,rung=rung,result=r));write(R/'TERNARY_LADDER1188.json',dict(rows=rows))
 flex=[]
 for i in range(8):
  if not admit(1,60,f'ternary_iid_{i}',deadline=END):r=dict(status='NOT_RUN_TIME_LIMIT',reason='No full60s call fits204min research boundary with final QA reserve.')
  else:r=call(dict(model=m,ct=random_packet(1188601000+i,False),lookahead=look,first_death=True),60,f'ternary_iid_{i}')
  flex.append(dict(kind='iid',case=i,seed=1188601000+i,result=r));write(R/'TERNARY_FLEXIBILITY1188.json',dict(rows=flex,summary=classify(flex) if len(flex)==8 else None))
 clock('ternary_complete',summary=classify(flex));checkpoint('wider three-step LP exposed controls ladder and iid flexibility')
if __name__=='__main__':main()
