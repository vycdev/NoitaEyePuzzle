"""Same new development packet, same120s cap, prior LP vs action-bit engine."""
from bk1184_common import *
from bk1184_stage1 import spec_for,grade
def main():
 clock('matched_benchmark_start');p=read(R/'DEV_INPUT_SEAL1184.json')['packets'][0];a=read(ROOT/p['packet']['answer']['path']);rows=[]
 for rung in ('NH24','R'):
  spec=spec_for(a,rung)
  for name,legacy in [('BINACT',False),('1180_LP',True)]:
   r=call(spec|dict(legacy_lp=legacy),120,f'matched120_{rung}_{name}')
   if r['status']=='SAT':o=read(ROOT/r['output']['path']);r['correct']=sum(v==w for v,w in zip(sum(o['plaintext'],[]),sum(a['plaintext'],[])))
   rows.append(dict(engine=name,rung=rung,cap=120,result=r));write(R/'MATCHED1180_1184.json',dict(rows=rows,same_input=p['packet']['input'],same_model=True,same_cap=True,no_regrading_historical_results=True))
 clock('matched_benchmark_complete')
if __name__=='__main__':main()
