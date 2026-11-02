from common901 import *
from finalize901 import final_label
NAMES={'HDR_I':'RW_HEADER_W9_H32__I_ARC','HDR_K':'RW_HEADER_W12_H24__K_N1'}
def run():
 clock('STAGE1B_FINALIZER_BEFORE');t=time.monotonic();old=json.loads((ROOT/'results/record_window_20261102/CONFIRM.json').read_text())['study']['groups'];cells={};ps=[]
 for cell,name in NAMES.items():
  q=json.loads((P/f'AGREEMENT_REPAIR1_STUDY_{cell}.json').read_text());a=q['parent'];e=old[name]
  tests={f:dict(new=a['events'][f],old=e['events']['joint_map_late'if f=='joint'else f],n=a['n'],old_n=e['n'],p=prop(a['events'][f],a['n'],e['events']['joint_map_late'if f=='joint'else f],e['n']))for f in ['MAPW','LATE5','joint']}
  ps.extend(x['p']for x in tests.values());language={}
  for lang,aa in a['language'].items():
   ee=e['languages'][lang]
   language[lang]={f:dict(new=aa['events'][f],old=ee['events']['joint_map_late'if f=='joint'else f],n=aa['n'],old_n=ee['n'],p=prop(aa['events'][f],aa['n'],ee['events']['joint_map_late'if f=='joint'else f],ee['n']))for f in tests}
  cells[cell]=dict(tests=tests,language_report_only=language,measurements=q)
 passed=min(ps)>=.01;label='AGREEMENT_PASS'if passed else'REBUILD_DISAGREES'
 result=dict(status=label,passed=passed,all_six_p=ps,rule='all six two-sided pooled two-proportion z p>=.01; no continuity correction',cells=cells,no_891_894_law_source_null_observer_counter_census_code_opened=True,readings='PROSE_READINGS.md',clause_if_disagrees='See failing tests; independent literal source sampling/appendix/private-status readings remain frozen. Statistical failure names a distribution disagreement, not an established code bug.',machine_seconds=charge('agreement_finalizer',t));save('AGREEMENT.json',result);clock('STAGE1B_CHECKPOINT',status=label,p=ps);print(canonical(dict(label=label,cells={c:x['tests']for c,x in cells.items()})),flush=True)
 return passed
if __name__=='__main__':
 import sys
 sys.exit(0 if run()else 2)
