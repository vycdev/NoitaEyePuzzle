from common878 import *
from collections import Counter,defaultdict
clock('recheck_before');groups=defaultdict(list)
p=ROOT/'results/source_returns_20261102/generated/anatomy/rows.jsonl'
with p.open() as f:
 for line in f:
  r=json.loads(line)
  if r['machine']=='I_ARC':groups[r['law']].append(r)
out={}
for name,rows in sorted(groups.items()):
 first=Counter();inside=0;late=0;disagree=0
 for r in rows:
  s=r['S2'];b=r['bins'];inside+=45<=s<=95
  clauses=[('S2<45',s>=45),('S2>95',s<=95),('bin0>6',b[0]<=6),('bin1<8',b[1]>=8),('bin2>24',b[2]<=24),('bin3<28',b[3]>=28),('bin4>24',b[4]<=24)]
  fail=next((n for n,ok in clauses if not ok),'PASS');first[fail]+=1;late+=fail=='PASS';disagree+=(fail=='PASS')!=r['LATE5']
 out[name]=dict(n=len(rows),S2_band=inside,LATE5=late,first_failure=dict(first),row_disagreements=disagree)
claims={'BIN':(48,11),'SHIFT':(322,11),'HALF':(447,85),'REAL':(887,302)}
write(D/'RECHECK.json',dict(input=str(p.relative_to(ROOT)),sha256=sha(p),cells=out,planner_agrees=all((out[k]['S2_band'],out[k]['LATE5'])==v for k,v in claims.items())))
checkpoint('recheck_complete',cells=out)
