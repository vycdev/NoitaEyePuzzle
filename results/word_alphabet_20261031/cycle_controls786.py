print('786_CYCLE_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
from cycles786 import cycles as fast
import random

def run():
 clock('cycle_controls_before');rng=random.Random(786098765);checks=[]
 for i in range(300):
  hs=[]
  for z in range(rng.randrange(1,26)):
   a,b=sorted(rng.sample(range(9),2));d=rng.randrange(-9,10);s=rng.randrange(0,20);hs.append(dict(i=a,j=b,offset=d,start=s,end=s+rng.randrange(1,40)))
  a=cycles(hs);b=fast(hs);assert a==b;checks.append([i,a])
 for m in [1,2,3]:
  hs=[dict(i=i,j=j,offset=0,start=0,end=50) for i,j in itertools.combinations(range(9),2) for z in range(m)];expected=36*math.comb(m,2)+sum(math.comb(9,k)*math.factorial(k-1)//2*m**k for k in range(3,9));assert fast(hs)==expected
  if m==1:assert cycles(hs)==expected
  checks.append(['complete_multigraph',m,expected])
 import cipher786 as C;C.init();full=[]
 for q in rows(G/'pilot/packets.jsonl'):
  hs=merged(C.M751.detect(q['S']))
  if len(hs)>28:continue
  a=cycles(hs);b=fast(hs);assert a==b;full.append(dict(trial=q['trial'],id=q['id'],M=len(hs),cycles=a))
  if len(full)==8:break
 assert len(full)==8
 save('FAST_MERGED_CYCLE_CONTROLS.json',dict(passed=True,micro_checks=len(checks),hash=digest(checks),full_size=full,proof='For a simple body cycle, the least numbered body is its unique root. The original tuple-set deduplicates two orientations. Counting iff first directed edge < reverse last edge counts exactly one orientation. Interval intersections, zero total shift, no immediate reversal and length<=8 are identical. Dynamic native arrays and64-bit overflow assertion do not truncate.',retired_large_cases='Retired pilot showed slow exact Python path enumeration. Native enumeration changes only execution cost, not the count or card.',clock=clock('cycle_controls_after')))
 r=read(D/'REPAIRS.json');r.append(dict(type='PERFORMANCE_EQUIVALENCE',fix='Compile the same exact merged-cycle enumeration before the fresh redraw;300 micro graphs,3 complete multigraph formulae and8retired full-size packets agree.',measurement_values_changed=False,receipt='FAST_MERGED_CYCLE_CONTROLS.json'));save('REPAIRS.json',r)
if __name__=='__main__':run()
