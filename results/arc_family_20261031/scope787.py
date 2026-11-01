print('787_DESCRIPTIVE_SCOPE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from tables787 import *
def run():
 receipts=[]
 for stage in ['pilot','main']:
  p=G/'tables'/(stage+'_tables.json');old=read(p);write(G/'superseded'/(stage+'_tables_before_b_scope.json'),old);before=filehash(p);new=build(stage)
  assert old['input_counts']==new['input_counts']and old['primitives']==new['primitives']and old['comparisons']==new['comparisons']and old['common_block_band']==new['common_block_band']
  for name,g in old['groups'].items():
   expected=copy.deepcopy(g);expected['flat_b_scope']=new['groups'][name]['flat_b_scope'];expected['B15_historical_benchmark']=expected.pop('B15');expected['Eye_midrank_historical_benchmark_b']=expected['Eye_midrank'].pop('b',None);expected['within_CMm5_historical_benchmark_b']=expected['within_CMm5'].pop('b',None);assert canonical(expected)==canonical(new['groups'][name])
  receipts.append(dict(stage=stage,initial_table_hash=before,corrected_table_hash=filehash(p)))
 write(D/'FLAT_B_SCOPE.json',dict(status='LATE_DESCRIPTIVE',blocked_field='Eye-specific masked flatness b placement',blocker='The four allowed receipts contain no masked symbol-frequency target. A raw Eye read to regenerate it is forbidden.',tables=receipts,verdict_values_changed=0,row_values_changed=0,historical_B15_counts_preserved_as_benchmark=True))
 checkpoint('descriptive_b_scope_complete')
if __name__=='__main__':run()
