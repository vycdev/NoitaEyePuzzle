from fnc972_common import *
from fnc972_pilot import one_cell

def main():
 f=read(R/'PILOT_FREEZE.json')
 for rel,h in f['solver_files'].items():
  # Administrative common adds only formatting helpers; freeze already includes these.
  assert sha(ROOT/rel)==h,('FROZEN_SOURCE_CHANGED',rel)
 order=[(r,A)for r in [2,1,3,4,5,0]for A in [27,30]]
 for ri,A in order:
  op=R/f'PILOT_{RULES[ri]}_A{A}.json'
  if op.exists()and len(read(op)['plants'])==2:continue
  clock('stage2_cell_before',rule=RULES[ri],A=A)
  assert used()<10500,'Leave25machine minutes for recount/closeout'
  one_cell(ri,A)
 clock('stage2_all_checkpoint')
if __name__=='__main__':main()
