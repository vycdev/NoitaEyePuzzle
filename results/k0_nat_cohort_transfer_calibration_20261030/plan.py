import json
from pathlib import Path
p=Path(__file__).resolve().parent
n=471000000
cohorts=[]
for c in range(64):
 a=[];b=[]
 while len(a)<4 or len(b)<4:
  if n%9<3:
   if len(a)<4:a.append(n)
  elif len(b)<4:b.append(n)
  n+=1
 cohorts.append([v for x in zip(a,b) for v in x])
assert len(set(sum(cohorts,[])))==512
(p/'JOBS.json').write_text(json.dumps([{'trial':t,'cohort':i} for i,co in enumerate(cohorts) for t in co],indent=2)+'\n')
