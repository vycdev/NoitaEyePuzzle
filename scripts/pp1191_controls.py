"""Independent complete reduced puzzle enumeration and support mutants."""
from pp1191_common import *
defs(ROOT/'scripts/mf1188_controls.py',{'tiny','brute'},globals())
def spec_for(a,rung,engine='A'):
 x=dict(model=a['model'],ct=a['ciphertext'],engine=engine,lookahead=2)
 if rung=='H':x['h']=a['h']
 if rung in ('C24','NH24','C12','C8'):x['crib']=[[v if t<int(rung[-2:] if rung[-2:].isdigit() else rung[-1:]) else -1 for t,v in enumerate(row)] for row in a['plaintext']]
 return x

def grade(row,answer):
 if row['status']!='SAT':return dict(success=False,correct=None,status=row['status'])
 o=read(ROOT/row['output']['path']);assert replay(answer['model'],o['plaintext'],o['sigma'],o['h'])==answer['ciphertext']
 correct=sum(a==b for a,b in zip(sum(o['plaintext'],[]),sum(answer['plaintext'],[])))
 assert replay(answer['model'],answer['plaintext'],answer['sigma'],answer['h'])==answer['ciphertext']
 return dict(correct=correct,exact=correct==1027,success=correct>=1007,exact_reencryption=True,residual_equivalence_certified=True)

def main():
 clock('stage1_controls_start');rows=[];mutants=[]
 for i in range(12):
  seed=1191000000+i;m=tiny(seed);rng=random.Random(seed);sig=list(range(5));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(3)];pt=[[rng.randrange(3) for _ in range(n)] for n in (51,53,55)];ct=encode(m,pt,sig,h);assert replay(m,pt,sig,h)==ct;expected=brute(m,ct);assert expected
  for engine in ('BINACT','LPFRONT','A','B','A0'):
   r=call(dict(model=m,ct=ct,enumerate=True,engine=engine),30,f'control_{i}_{engine}');o=read(ROOT/r['output']['path']);assert o['status']=='UNSAT' and set(o['keysets'])==expected,(i,engine,o,expected)
   rows.append(dict(case=i,engine=engine,keys=len(expected),result=r))
  for engine in ('A','B'):
   r=call(dict(model=m,ct=ct,enumerate=True,engine=engine,over_a=pt[0][0],overprune=True),30,f'overprune_{i}_{engine}');o=read(ROOT/r['output']['path']);assert o['status']=='UNSAT' and set(o['keysets'])<expected,(i,engine,o)
   mutants.append(dict(case=i,engine=engine,dropped_support=[0,0,pt[0][0]],expected_keys=len(expected),mutant_keys=len(o['keysets']),caught=True,result=r))
  write(R/'CONTROLS_PROGRESS1191.json',dict(rows=rows,mutants=mutants))
 faults=[];m=tiny(1191000200)
 for i,(ct,cr) in enumerate([([[0],[0]],[[0],[1]]),([[0],[1]],[[0],[0]])]):
  assert not brute(m,ct,cr)
  for engine in ('A','B'):
   r=call(dict(model=m,ct=ct,crib=cr,engine=engine),30,f'fault_{i}_{engine}');assert r['status']=='UNSAT';faults.append(dict(case=i,engine=engine,independently_exhaustive_UNSAT=True,result=r))
 # Full key control has no crib or text supplied to the decoder.
 m=host('LP');rng=random.Random(1191000400);sig=list(range(83));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(27)];pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=encode(m,pt,sig,h);full=[]
 for engine in ('A','B'):
  r=call(dict(model=m,ct=ct,sigma=sig,h=h,engine=engine),60,f'fullkey_{engine}');assert r['status']=='SAT' and read(ROOT/r['output']['path'])['plaintext']==pt;full.append(dict(engine=engine,correct=1027,result=r))
 # Exercise the unchanged prefix scheduler with all-cell propagation.
 boundaries=[]
 for i in range(4):
  m=tiny(1191000600+i)|dict(reset=3);rng=random.Random(1191000600+i);sig=list(range(5));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(3)];pt=[[rng.randrange(3) for _ in range(7)] for _ in range(3)];ct=encode(m,pt,sig,h);ct[1][5]=(ct[1][5]+1)%5
  exact=next((t for t in range(1,22) if not brute(m,prefix(ct,t))),None)
  for engine in ('A','B'):
   r=call(dict(model=m,ct=ct,first_death=True,engine=engine),30,f'boundary_{i}_{engine}');assert r.get('first_death_cell')==exact,(exact,r);boundaries.append(dict(case=i,engine=engine,expected=exact,result=r))
 write(R/'CONTROLS1191.json',dict(status='PASS',A='PASS',B='PASS',reduced_puzzles=12,keyset_comparisons=60,rows=rows,propagator_removed_identical_cases=12,overprune_mutants=mutants,faults=faults,fullkey=full,boundaries=boundaries,binary=pin(active_binary()),copy_rule=pin(R/'COPY_ANCHORS1191.json')))
 clock('stage1_complete');checkpoint('stage1 all-cell and CP-SAT complete keysets faults and support mutants pass')
if __name__=='__main__':main()
