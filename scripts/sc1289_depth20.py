"""Spend remaining pilot time on the requested depth20 if replay used a case share."""
from sc1289_stage1 import *

def main():
 clock('depth20_extension_begin');deadline=read(R/'STAGE1_START.json')['monotonic']+4500;remaining=deadline-time.monotonic()-15
 jobs=[]
 for name in ('FI83','FI62'):
  curve_rows=read(R/('CURVE_'+name+'.json'))['rows']
  actual=[]
  for row in curve_rows:
   lp=G/'outputs'/(row['tag']+'.json.layers.json')
   if lp.exists():actual.extend(z['depth'] for z in read(lp)['layers'])
  if max(actual,default=0)>=20 or any(r['certificate'] for r in curve_rows):continue
  if remaining<60:continue
  p=dict(read(G/'inputs'/(name+'.json')),curve_case=name+'extension',saved_soft=str(G/'outputs'/('prepare_'+name+'.json')),target_depth=20)
  jobs.append((name,p,min(900,int(remaining))))
 with ThreadPoolExecutor(max_workers=2) as pool:
  fs=[pool.submit(target_call,name+'_depth20_extension',p,cap) for name,p,cap in jobs]
  rows=[f.result() for f in fs]
 dump('DEPTH20_EXTENSION',dict(rows=rows,stage1_total_seconds=time.monotonic()-read(R/'STAGE1_START.json')['monotonic'],purpose='Use remaining 75-minute pilot allowance to attempt the actual depth20 target; no solver settings or inputs change.'))
 checkpoint('DEPTH20_EXTENSION')
if __name__=='__main__':main()
