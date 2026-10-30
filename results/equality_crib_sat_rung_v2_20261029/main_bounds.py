"""Human-readable certified bounds after the entire main is closed and graded."""
from experiment import *

def analyze():
 rows=json.loads((G/'main_grade.json').read_text());cells=[]
 for mode in MODES:
  for level in LEVELS:
   pp=[r for r in rows if r['mode']==mode and r['level']==level and r['kind']=='plant'];nn=[r for r in rows if r['mode']==mode and r['level']==level and r['kind']=='null']
   counts=[max(r['classes_found'],int(r['generating_class_feasible'])) for r in pp];bits=[math.log2(v) for v in counts]
   cells.append({'mode':mode,'level':level,'raw_classes_found':[r['classes_found'] for r in pp],'certified_count_lower_bound':counts,'certified_bits_lower_bound':bits,'relations':['=' if r['count_exact'] else '>=' for r in pp],'complete':sum(r['count_exact'] for r in pp),'capped':sum(not r['count_exact'] for r in pp),'count_capped':sum(r['status']=='COUNT_CAPPED' for r in pp),'time_capped':sum(r['status']=='TIME_CAPPED' for r in pp),'planted_enumerated':sum(r['planted_class_enumerated'] for r in pp),'generating_class_feasible':sum(r['generating_class_feasible'] for r in pp),'minimum_accuracy_all_classes':[r['minimum_accuracy_all_classes'] for r in pp],'minimum_accuracy_enumerated':[r['minimum_accuracy_enumerated'] for r in pp],'null_UNSAT':sum(r['count_exact'] and r['classes_found']==0 for r in nn),'null_capped':sum(not r['count_exact'] for r in nn),'renaming_classes_found':[r['renaming_classes_found'] for r in pp]})
 lines=['|Reader|Level|Certified class counts (=exact; ≥lower bound)|Bits left|Complete/count-cap/time-cap|Planted enumerated|Minimum accuracy over completed sets|Null UNSAT/capped of12|','|---|---|---|---|---|---|---|---|']
 for c in cells:
  counts=', '.join(('' if rel=='=' else '≥')+str(v) for v,rel in zip(c['certified_count_lower_bound'],c['relations']));bits=', '.join(('' if rel=='=' else '≥')+f'{v:.4f}' for v,rel in zip(c['certified_bits_lower_bound'],c['relations']));acc=[v for v in c['minimum_accuracy_all_classes'] if v is not None]
  accuracy=f'{100*min(acc):.4f}%' if acc else 'UNKNOWN'
  lines.append(f"|{c['mode']}|{c['level']}|{counts}|{bits}|{c['complete']}/{c['count_capped']}/{c['time_capped']}|{c['planted_enumerated']}/12|{accuracy}|{c['null_UNSAT']}/{c['null_capped']}|")
 dump(H/'MAIN_CERTIFIED_BOUNDS.json',{'cells':cells,'source_grade':digest(G/'main_grade.json'),'raw_assessment':digest(H/'ASSESSMENT.json'),'no_solver_calls':True,'rule':'Exact counts unchanged. A zero-witness time-capped plant has the independently physically validated generating class, certifying>=1 class/>=0bits. No capped set passes an exhaustive-accuracy criterion.'});(H/'MAIN_CERTIFIED_TABLE.md').write_text('\n'.join(lines)+'\n');return cells

if __name__=='__main__':analyze()
