import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common757 import *
import random

def run(prefix):
 # This fixture has fixed ground truth, zero tolerance, and no Eye coordinates or values.
 r=random.Random(757000322);S=[[r.randrange(83) for _ in range(n)] for n in L]
 for i in range(9):S[i][:OPEN[i]+1]=prefix[i][:OPEN[i]+1]
 truth=[];plans=[]
 for members,starts in [([0,1],[50,55]),([3,4,5],[40,45,50]),([6,7,8],[60,64,68])]:
  tokens=list(range(14));r.shuffle(tokens)
  while len(tokens)<28:
   a=r.randrange(14)
   if a!=tokens[-1]:tokens.append(a)
  left=[a for a in range(14) if a!=tokens[0]];right=[a for a in range(14) if a!=tokens[-1]]
  for k,(i,t) in enumerate(zip(members,starts)):
   perm=list(range(83));r.shuffle(perm);S[i][t:t+28]=[perm[a] for a in tokens];S[i][t-1]=perm[left[k]];S[i][t+28]=perm[right[k]]
  for k,j in itertools.combinations(range(len(members)),2):truth.append(dict(i=members[k],j=members[j],start=starts[k],other_start=starts[j],length=28))
  plans.append(dict(members=members,starts=starts,length=28))
 H=Slow.slow_detect(S);got=components_bfs(H);T=components(truth);stats=lambda c:[sum(map(len,c)),len(c),sum(len(v)-1 for v in c)]
 assert stats(got)==stats(T)==[224,84,140],dict(detected=stats(got),truth=stats(T),passages=len(H))
 assert rigid_independent(got)==(3,28);save('STRICT_KNOWN_MAP_CONTROL.json',dict(status='PASS',seed=757000322,truth_RJM=[224,84,140],detected_RJM=stats(got),tolerance=0,plans=plans,rigid_runs=3,longest=28,independent_slow_detector=True))
 return S,H
