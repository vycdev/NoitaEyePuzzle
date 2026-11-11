"""Replayable layer-child checks, outside the timed curve samples."""
from sc1289_stage1 import *

def main():
 clock('layer_harness_checks')
 if not (R/'LAYER_HARNESS_CHECK.json').exists():
  h=modules();p,a=h.plant('FI',1266000030001,26,120,'T','pilot');p.update(fixed_actions={str(j):r for j,r in enumerate(a['T'])},fixed_q=a['q'],curve_case='known_key_harness',target_depth=12,saved_soft=str(G/'outputs/prepare_FI83.json'))
  row=target_call('known_key_harness',p,120);assert row['complete'] and row['certificate'];dump('LAYER_HARNESS_CHECK',dict(status='PASS',row=row))
 if not (R/'WRONG_BIJECTIVE_CONTROL.json').exists():
  p=read(G/'inputs/FI83.json');wrong=dict(p['fixed_names']);g=early(p)[0];other=next(v for v in early(p) if v!=g);wrong[str(g)],wrong[str(other)]=wrong[str(other)],wrong[str(g)]
  row=target_call('wrong_bijective_FI83',dict(p,fixed_names=wrong,curve_case='wrong_bijective_FI83',target_depth=12,saved_soft=str(G/'outputs/prepare_FI83.json')),120);assert row['status']=='UNSAT' and not row['certificate'];dump('WRONG_BIJECTIVE_CONTROL',dict(status='PASS',wrong_names=2,bijection_preserved=True,changes_earliest_opening_name=True,row=row))
 for name in ('LAYER_HARNESS_CHECK','WRONG_BIJECTIVE_CONTROL'):
  x=read(R/(name+'.json'));assert x['status']=='PASS'
  for key in ('input','output','log'):assert pin(ROOT/x['row'][key]['path'])==x['row'][key]
 print('LAYER HARNESS CHECKS PASS')
if __name__=='__main__':main()
