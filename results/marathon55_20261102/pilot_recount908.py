"""Audit16 pilot plants/cell, all admitted constraints and conjunction."""
import recount908 as Q
R=Q.R
from run908 import D,G,C,time

def run():
 R.clock('stage6_pilot_supplement_before')
 Q.lib=C.CDLL(str(G/'recount908.dylib'));Q.lib.recount908.argtypes=[C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
 counts={};cases=[];comparisons=0
 for q in R.scan(G/'pilot.jsonl'):
  if q['kind']!='plant':continue
  cell=q['machine']+'__'+str(q['A'])
  if counts.get(cell,0)>=16:continue
  checks={}
  for name,which in R.variants():
   baseline,lo,hi=Q.recount(q,which);saved=q['rows'][name]
   assert (str(baseline),str(lo),str(hi))==(saved['base_survivors'],saved['survivors_lower'],saved['survivors_upper']),(cell,q['i'],name)
   checks[name]=dict(base=str(baseline),lower=str(lo),upper=str(hi));comparisons+=1
  cases.append(dict(cell=cell,i=q['i'],checks=checks));counts[cell]=counts.get(cell,0)+1
 assert len(counts)==4 and all(n==16 for n in counts.values())
 R.write(D/'PILOT_RECOUNT.json',dict(passed=True,plants_per_cell=counts,plant_count=64,compared_integer_intervals=comparisons,cases=cases,scope='Independent positive-DP exact prefix counts and independently rebuilt late-face selection/union bounds; same author and905 bank histogram as primary recount. Extra verification closes stopped-pilot interval implementation coverage; no settings or outcomes changed.'))
 R.clock('stage6_pilot_supplement_complete',plants=64,intervals=comparisons,passed=True)
if __name__=='__main__':
 R.WALL_START=time.monotonic();status='PASS'
 try:run()
 except BaseException as e:status=type(e).__name__+': '+str(e);raise
 finally:R.finish_cpu('pilot_recount',status)
