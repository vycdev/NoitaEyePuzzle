"""Censor-aware descriptive curve analysis, without changing selection or solving."""
from experiment import *

def analyze():
 source=json.loads((H/'CURVE.json').read_text());cells=[]
 for c in source['cells']:
  cc=dict(c);rr=[r for r in source['rows'] if r['mode']==c['mode'] and 3*r['l']==c['length']]
  # After production grading each planted key/text is physically validated.
  # Thus even a zero-witness timeout has at least the generating class (>=1,>=0bits).
  counts=[max(r['classes_found'],int(r['generating_class_feasible'])) for r in rr]
  bits=[math.log2(v) if v else None for v in counts]
  cc['solver_bits_left']=c['bits_left'];cc['certified_count_lower_bound']=counts;cc['bits_left']=bits
  cc['mean_bits_lower_bound']=statistics.mean(bits) if bits and all(v is not None for v in bits) else None
  cc['zero_witness_timeouts']=sum(r['status']=='TIME_CAPPED' and r['classes_found']==0 for r in rr);cells.append(cc)
 slopes={}
 for mode in MODES:
  cc=[c for c in cells if c['mode']==mode and c['mean_bits_lower_bound'] is not None];xs=[c['independent_equality_positions'] for c in cc];ys=[c['mean_bits_lower_bound'] for c in cc]
  xm=statistics.mean(xs);ym=statistics.mean(ys);denom=sum((x-xm)**2 for x in xs)
  slope=sum((x-xm)*(y-ym) for x,y in zip(xs,ys))/denom if denom else None
  censored=any(c['complete']<3 for c in cc)
  slopes[mode]={'bits_per_added_independent_equality_position':slope,'censored':censored,'true_slope_identified':not censored,'interpretation':'Descriptive regression of certified count lower bounds; at zero-witness timeouts, the separately physically validated generating class certifies>=1 class and>=0bits. A censored slope is neither a bound nor an estimate of the true slope. Ciphertext length and equality count change together.'}
 result={'complete':source['complete'],'source_curve':digest(H/'CURVE.json'),'rows':source['rows'],'cells':cells,'slopes':slopes,'no_new_solver_calls':True,'censoring_rule':'Physically validated planted feasibility supplies>=1 class for a zero-witness TIME_CAPPED output; exact counts are unchanged. Raw solver counts and bits remain preserved in CURVE.json.'};dump(H/'CURVE_ANALYSIS.json',result);return result

if __name__=='__main__':analyze()
