"""Separate key and named-plaintext projections of already-sealed graded sets."""
from experiment import *

def analyze():
 entries=[]
 for gp in sorted(G.glob('*_grade.json')):
  raw=json.loads(gp.read_text())
  if not isinstance(raw,list):continue
  for r in raw:
   p=json.loads((G/r['packet']).read_text());o=json.loads((G/r['output']).read_text());keys=set();texts=set()
   for w in o['witnesses']:
    sig=signature(p,w['key'],w['words']);keys.add(sig[:2]);texts.add(sig[2])
   count=len(texts);entries.append({'cohort':gp.stem.removesuffix('_grade'),'seed':r['seed'],'mode':r['mode'],'level':r['level'],'kind':r['kind'],'total_length':3*r['l'],'joint_classes_found':r['classes_found'],'key_projections_found':len(keys),'named_plaintexts_found':count,'named_plaintext_bits':math.log2(count) if count else None,'relation':'=' if r['count_exact'] else '>=','minimum_accuracy_all_classes':r['minimum_accuracy_all_classes'],'minimum_accuracy_enumerated':r['minimum_accuracy_enumerated'],'interpretation':'Exact distinct-text count only when the joint set is complete; otherwise a lower bound over enumerated witnesses, with generating feasibility separately known for plants.'})
 dump(H/'PROJECTION_COUNTS.json',{'entries':entries,'no_solver_calls':True,'scope':'Derived only from saved closed production-graded sets; does not change the unchanged joint-class verdict.'});return entries

if __name__=='__main__':
 rows=analyze();print(json.dumps([r for r in rows if r['cohort']=='extend72_332010200']))
