"""Post-seal logical information bounds; no new fits or solver calls."""
from experiment import *

def analyze():
 rows=json.loads((G/'main_grade.json').read_text());entries=[];mismatches=[]
 for mode in MODES:
  for pair in range(12):
   arm={r['level']:r for r in rows if r['mode']==mode and r['pair']==pair and r['kind']=='plant'};a,b=arm['C0'],arm['C1']
   p0=json.loads((G/a['packet']).read_text());p1=json.loads((G/b['packet']).read_text());o0=json.loads((G/a['output']).read_text());o1=json.loads((G/b['output']).read_text())
   outside=[];inside=[]
   for w in o0['witnesses']:
    words=w['words'];sig=signature(p0,w['key'],words)
    (inside if all(words[x][i:i+L]==words[y][j:j+L] for x,i,y,j,L in p1['equalities']) else outside).append(sig)
   c1set={signature(p1,w['key'],w['words']) for w in o1['witnesses']}
   missing=len(set(inside)-c1set) if b['count_exact'] else None
   if missing or p0['cipher']!=p1['cipher']:mismatches.append({'mode':mode,'pair':pair,'inside_C0_classes_missing_from_complete_C1':missing})
   exact=a['count_exact'] and b['count_exact'];delta=math.log2(a['classes_found']/b['classes_found']) if exact else None
   lower=math.log2((b['classes_found']+len(outside))/b['classes_found']) if b['count_exact'] else 0.0
   entries.append({'mode':mode,'pair':pair,'seed':a['seed'],'C0_complete':a['count_exact'],'C1_complete':b['count_exact'],'C0_classes_enumerated':a['classes_found'],'C1_classes_enumerated':b['classes_found'],'C0_enumerated_outside_C1':len(outside),'C0_enumerated_inside_C1':len(inside),'C0_minus_C1_bits_exact':delta,'C0_minus_C1_bits_certified_lower_bound':delta if exact else lower,'proof':'C1 is a subset of C0. If C1 has exact N classes and m enumerated C0 classes fail C1, C0 has at least N+m classes. Without a complete C1 count only the nonnegative structural bound is used.','inside_C0_missing_from_complete_C1':missing})
 result={'entries':entries,'source_grade':digest(G/'main_grade.json'),'no_solver_calls':True,'scope':'Post-seal deterministic set-inclusion bounds, not a new success rule or fresh validation.','consistency_mismatches':mismatches};dump(H/'INFORMATION_LIMITS.json',result);return result

if __name__=='__main__':
 r=analyze();print(json.dumps({'exact_comparisons':[(e['mode'],e['pair'],e['C0_minus_C1_bits_exact']) for e in r['entries'] if e['C0_minus_C1_bits_exact'] is not None],'positive_certified_gain_bounds':sum(e['C0_minus_C1_bits_certified_lower_bound']>0 for e in r['entries']),'consistency_mismatches':r['consistency_mismatches']}))
