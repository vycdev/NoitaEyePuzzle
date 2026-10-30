import sys,json
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D),str(D/'dependencies')]
from tc365 import coefficient
from prefix import coefficient as oracle
count=0
for k in range(4):
 for nf in range(k+1):
  for ng in range(k-nf+1):
   own=coefficient(k,nf,ng)
   assert own==oracle(7,100*k+10*nf+ng)*54/35
   count+=1
print(json.dumps({'coefficient_states':count,'exact_agreement':count,'nonuniform':coefficient(1,0,0)!=coefficient(1,1,0)}))
