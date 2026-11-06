"""Report-only ciphertext-only opening-tree power and cost on exposed plants."""
from ot1096_tree import *

def prepare():
 clock('stage2_prepare_before')
 f=read(ROOT/'results/cribdeck_1089_20261106/REFUTATION_FREEZE1089.json')
 cases=[c for c in f['cases']if c['recipe']=='PORT10'];assert len(cases)==2
 rows=[]
 for c in cases:
  for k in ['plant','null']:
   p=ROOT/c[k]['path'];assert sha(p)==c[k]['sha256']
   x=read(p);target=G/f'inputs/pilot{c["i"]}_{k}.json'
   write(target,dict(recipe=x.get('recipe',recipe('PORT10')),ciphertext=x['ciphertext']))
   rows.append(dict(case=c['i'],kind=k,input=pin(target),exposed_source=c[k]))
 write(R/'PILOT_INPUT_SEAL1096.json',dict(before_calls=True,cases=rows,freeze=pin(R/'OPENTREE1096.json')))
 clock('stage2_prepared')

def run(i):
 clock('stage2_pilot_before',case=i)
 f=read(R/'OPENTREE1096.json');rows=[]
 for k in ['plant','null']:
  x=read(G/f'inputs/pilot{i}_{k}.json');label=f'pilot{i}_{k}'
  tree=opentree(x['recipe'],x['ciphertext'],label,node_cap=f['node_cap_seconds'],leaf_cap=f['leaf_cap_seconds'],seconds=480,max_calls=12000)
  rows.append(dict(case=i,kind=k,tree=pin(G/f'trees/{label}.json'),status=tree['status'],exact_coverage_complete=tree['exact_coverage_complete'],coverage_fraction=tree['coverage_fraction'],covered=tree['covered'],calls=len(tree['calls']),legal_leaves=sum(r['call']['classes']>0 for r in tree['leaves']),unresolved_leaves=tree['unresolved_leaves'],depth_stats=tree['depth_stats'],total_seconds=sum(r['call']['seconds']for r in tree['calls'])))
 write(R/f'PILOT{i}_OUTPUT_SEAL1096.json',dict(before_new_grading=True,rows=rows))
 clock('stage2_pilot_complete',case=i,rows=[{k:v for k,v in r.items()if k not in ['tree','depth_stats']}for r in rows])

def grade():
 clock('stage2_grade_before');rows=[]
 original=read(ROOT/'results/cribdeck_1089_20261106/REFUTATION_FREEZE1089.json')
 for i in range(2):
  seal=read(R/f'PILOT{i}_OUTPUT_SEAL1096.json')
  source=next(c for c in original['cases']if c['recipe']=='PORT10'and c['i']==i)
  answer=read(ROOT/source['plant']['path']);true=answer['plaintext'][4][:9]
  assert prefix_crib(true)==[r[:n]for r,n in zip(answer['plaintext'],SHAPE)]
  for row in seal['rows']:
   tree=read(ROOT/row['tree']['path']);pruned_true=any(r['empty']and true[:len(r['prefix'])]==r['prefix']for r in tree['calls'])
   actual=[r for r in tree['leaves']if r['prefix']==true]
   selected=[]
   for r in actual:
    o=read(ROOT/r['call']['output']['path'])
    for w in o['witnesses']:
     correct=sum(a==b for x,y in zip(answer['plaintext'],w['text'])for a,b in zip(x,y))
     valid=encode(answer['recipe'],w['text'],w['naming'],w['classmap'])==answer['ciphertext']
     selected.append(dict(correct=correct,reencrypts=valid,owner_recovery=correct>=1007 and valid))
   rows.append(dict(**row,true_prefix_pruned=pruned_true if row['kind']=='plant'else None,true_leaf_reached=bool(actual)if row['kind']=='plant'else None,true_leaf_recovery=selected if row['kind']=='plant'else None))
 plants=[r for r in rows if r['kind']=='plant'];nulls=[r for r in rows if r['kind']=='null']
 complete=all(r['exact_coverage_complete']for r in rows)
 recovered=all(any(q['owner_recovery']for q in r['true_leaf_recovery'])for r in plants)
 # Completed-tree price is a measured development cost, not a universal timing bound.
 price=(max(r['total_seconds']for r in plants)+4*max(r['total_seconds']for r in nulls))/2 if complete else None
 passes=complete and recovered and price<=4200
 write(R/'PILOT1096.json',dict(report_only=True,rows=rows,complete=complete,true_leaf_recovered_both=recovered,eye_plus_four_nulls_two_worker_seconds=price,priced_within70minutes=bool(price is not None and price<=4200),passed=passes,verdict='PASS'if passes else'OPENTREE_WALL'if not complete else'REQUEST_DRAFT_REQUIRED',pricing_scope='Measured exposed development maximum per kind divided by2workers. Not a proven Eye runtime bound. Incomplete trees have no finite supported full-tree estimate.'))
 clock('stage2_complete',passed=passes,complete=complete,price=price)
 checkpoint('stage2 measured opening tree power and pruning')

if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 elif sys.argv[1]=='run':run(int(sys.argv[2]))
 elif sys.argv[1]=='grade':grade()
