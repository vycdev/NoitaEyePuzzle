"""Independent prefix oracles for the budgeted prefix scheduler."""
from mf1188_common import *
from mf1188_controls import tiny,brute

def main():
 clock('probe_controls_start');assert child('scripts/mf1188_probebuild.py',[],90,'probe_build')['reason']=='EXIT';rows=[]
 for i in range(12):
  seed=1188003000+i;m=tiny(seed);rng=random.Random(seed);sig=list(range(5));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(3)];pt=[[rng.randrange(3) for _ in range(n)] for n in (51,53,55)];ct=encode(m,pt,sig,h)
  if i%3:ct[i%3][-1]=(ct[i%3][-1]+1)%5
  exact=None
  for n in range(1,sum(map(len,ct))+1):
   if not brute(m,prefix(ct,n)):exact=n;break
  r=call(dict(model=m,ct=ct,lookahead=2,first_death=True),30,f'probe_boundary_{i}');assert r['status']==('SAT' if exact is None else 'UNSAT') and r.get('first_death_cell')==exact,(i,r,exact);rows.append(dict(case=i,exact=exact,result=r))
 write(R/'PROBE_CONTROLS1188.json',dict(status='PASS',cases=12,rows=rows,binary=pin(G/'mf1188_probe'),code=pin(ROOT/'scripts/mf1188_probe.cpp'),schedule='Exponential64,128,... with initial perprobe min(15s,total/6), spend remainingbudget at an unresolved singlecell boundary; onCAP lower only a computational ceiling and probe smaller midpoint; onlyUNSAT sets deathupperbound. Exact bisection once an UNSATupperbound exists. EverySATboundary is replayed. This changes scheduling only, not legal keys or complete leaf replay.',before_flex_or_Eye=True));clock('probe_controls_complete')
if __name__=='__main__':main()
