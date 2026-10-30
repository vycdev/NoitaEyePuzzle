#!/usr/bin/env python3
import itertools,json,statistics,sys,math
from pathlib import Path
R=Path(__file__).resolve().parent
G=R/'generated'; REFERENCE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/saved_cohort_pilot_window_table_20261030')
def read(p):return json.loads(p.read_text())
def boolean(S):
 c=[0]*64;o=[0]*64
 for left,right in itertools.combinations(S,2):
  eq=[a==b for a,b in zip(left,right)]
  if not eq or not eq[0] or all(eq):continue
  d=eq.index(False)
  for k in range(1,65):
   if d+k<len(eq):o[k-1]+=1;c[k-1]+=eq[d+k]
 return c,o
def quant(x,p):
 x=sorted(x);v=(len(x)-1)*p;i=math.floor(v);return x[i]*(1-(v-i))+x[min(i+1,len(x)-1)]*(v-i)
result={}
for s in (398,406,419,370,393,381):
 rows=read(G/'sealed'/f'{s}_export.json');counts=read(G/'sealed'/f'{s}_counts.json');assert len(rows)==len(counts)
 for row,c in zip(rows,counts):
  a,b=boolean(row['S']);assert a==c['lag_counts'] and b==c['opportunities']
 result[str(s)]={'boolean_count_agreement':len(rows)}
published=read(REFERENCE/'receipts/table.json')
for s in (370,393,381):
 z=published[f'{s}/K0'];med=read(REFERENCE/'generated/sealed'/f'{s}_K0_medians.json');con=med['construction'];val=med['validation'];lo,hi=[quant(con,p) for p in (.025,.975)];assert all(abs(x-y)<1e-9 for x,y in zip([lo,hi],z['median95']));k=[sum(v<lo for v in val),sum(lo<=v<=hi for v in val),sum(v>hi for v in val)];assert k==[z['validation'][t]['count'] for t in ('below','inside','above')];result[str(s)].update(validation_counts=k,reference_quantile_delta=max(abs(x-y) for x,y in zip([lo,hi],z['median95'])))
(R/'SUPPLEMENT_VERIFICATION.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
