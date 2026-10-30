"""Exact/one-sided crib information contrasts from sealed development sets."""
from experiment import *

def analyze():
 rows=json.loads((G/'rehearsal_grade.json').read_text());out=[]
 for mode in MODES:
  for pair in range(2):
   rr={r['level']:r for r in rows if r['mode']==mode and r['pair']==pair and r['kind']=='plant'};a,b=rr['C0'],rr['C1']
   exact=a['count_exact'] and b['count_exact'];bounded=not a['count_exact'] and b['count_exact'] and a['bits_left'] is not None
   value=a['bits_left']-b['bits_left'] if exact or bounded else None
   out.append({'mode':mode,'pair':pair,'C0_classes_found':a['classes_found'],'C0_exact':a['count_exact'],'C1_classes_found':b['classes_found'],'C1_exact':b['count_exact'],'C0_minus_C1_bits':value,'relation':'=' if exact else '>=' if bounded else 'UNKNOWN','scope':'throwaway rehearsal only, joint projected key/plaintext classes'})
 dump(H/'REHEARSAL_BIT_REDUCTION.json',{'rows':out,'source_grade':digest(G/'rehearsal_grade.json'),'no_solver_calls':True});return out

if __name__=='__main__':print(json.dumps(analyze()))
