print('786_VERIFY_CONTROL_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from v2context786 import *
from validate786 import independent_module
from cycles786 import cycles as fast
import random
clock('independent_cycle_controls_before');m=independent_module();rng=random.Random(786098765);values=[]
for i in range(300):
 hs=[]
 for z in range(rng.randrange(1,26)):
  a,b=sorted(rng.sample(range(9),2));d=rng.randrange(-9,10);s=rng.randrange(0,20);hs.append(dict(i=a,j=b,offset=d,start=s,end=s+rng.randrange(1,40)))
 want=fast(hs);got=m.cycles([(h['i'],h['j'],h['offset'],h['start'],h['end']) for h in hs]);assert got==want;values.append(got)
 if i%20==0:beat()
for multiplicity in [1,2,3]:
 hs=[dict(i=i,j=j,offset=0,start=0,end=50) for i,j in itertools.combinations(range(9),2) for z in range(multiplicity)];expected=36*math.comb(multiplicity,2)+sum(math.comb(9,k)*math.factorial(k-1)//2*multiplicity**k for k in range(3,9));assert m.cycles([(h['i'],h['j'],h['offset'],h['start'],h['end']) for h in hs])==expected
save('INDEPENDENT_CYCLE_CONTROLS.json',dict(passed=True,micro=300,complete_multigraphs=[1,2,3],values_hash=digest(values),algorithm='Memoized completion counts by body set, accumulated shift and surviving interval; sums both orientations and divides by2. Different from production direct-path enumeration and orientation selection.',clock=clock('independent_cycle_controls_after')))
