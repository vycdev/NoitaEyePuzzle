"""Post-seal requested per-position and projected-crib rank diagnostics."""
from cb1183_common import *
def main():
 assert(R/'DEV_SEALS1183.json').exists()and(R/'POWER1183.json').exists()
 x=read(R/'POWER1183.json');rows=[]
 for g in x['rows']:
  seed=g['seed'];a=read(G/f'answers/plant_{seed}.json');raw=read(G/f'outputs/dev_{seed}.beam.json')['raw_beam'];truth=[''.join(ABC[v]for v in r[:12])for r in a['plaintext']];best=raw[0]['prefixes']
  def proj(p,n):return tuple(r[:min(n,OPEN[i])]for i,r in enumerate(p))
  per=[dict(cell=t,correct=sum(best[b][t]==truth[b][t]for b in range(9)),total=9)for t in range(12)]
  g['final_top1_per_position']=per;g['true_C12_projection_rank']=next((i+1 for i,e in enumerate(raw)if proj(e['prefixes'],12)==proj(truth,12)),None);g['true_C8_projection_rank']=next((i+1 for i,e in enumerate(raw)if proj(e['prefixes'],8)==proj(truth,8)),None)
  assert sum(r['correct']for r in per)==g['top1_correct12']
  rows.append(dict(seed=seed,per_position=per,true_C12_projection_rank=g['true_C12_projection_rank'],true_C8_projection_rank=g['true_C8_projection_rank']))
 write(R/'POWER1183.json',x);write(R/'GRADE_DETAILS1183.json',dict(rows=rows,original_per_cell_top1='Cumulative accuracy at each beam depth, potentially a different top1 state at each depth.',final_top1_per_position='Per-position accuracy across9 bodies for the final top1 complete opening.',no_selection_or_success_rule_change=True,post_seal=True))
if __name__=='__main__':main()
