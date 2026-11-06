"""Frozen random180-leaf power and runtime sample plus exposed true leaves."""
from op1099_leaf import *
def freeze():
 clock('stage1_freeze_before')
 for f in ['REDUCED_CONTROLS1099.json','FULL_CONTROLS1099.json','SELECTOR_CONTROL1099.json']:assert read(R/f)['status']=='PASS'
 measurement=read(R/'EXPOSED_MEASUREMENT1099.json')
 def fn(path,name):return ast.dump(next(n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef)and n.name==name),include_attributes=False)
 assert fn(ROOT/'scripts/op1099_solver.py','solve')==fn(ROOT/'scripts/cd1089_solver.py','solve')
 for name in ['recipe','classes','encode','decode']:assert fn(ROOT/'scripts/op1099_models.py',name)==fn(ROOT/'scripts/cd1089_models.py',name)
 order=list(itertools.product(range(27),repeat=2));rng=random.Random(1099200000);sample=rng.sample(order,180)
 true=[]
 for i in range(2):true.append(read(G/f'answers/pilot{i}.json')['plaintext'][0][:2])
 write(R/'OPENPAIR1099.json',dict(status='FROZEN_BEFORE_PILOT',hypotheses=729,model='Unchanged1086/1089PORT10exact swap circuit with arbitrary initial83glyph naming.',crib='Two source letters at offsets0and1of all nine bodies.',leaf_cap_seconds=5,class_cap=256,cap_choice='Exposed5/15/30second true-leaf measurements and5second wrong leaves. Five seconds permits twice the2.47second/leaf average75minute envelope; full729x4pilot exceeds Stage2time, so frozen random180sample plus true leaf is used. No class-cap encounter in short measurement;256is a storage ceiling only.',measurement=pin(R/'EXPOSED_MEASUREMENT1099.json'),census='Enumerate distinct complete plaintext vectors by forbidden full-trie source assignments. Only COMPLETE eligible for selection. Any time/class cap UNRESOLVED, never EMPTY.',selector=pin(OLD/'SELECTOR1076.json'),selection='Sum frozen English conditional log probabilities across independently reset bodies. Lexicographic flattened letters then canonical naming/classmap tie. Cross-leaf global top class; runner-up is second class including same-leaf alternatives. No A27selection.',sample_seed=1099200000,random_sample=[list(p)for p in sample],sample_size=180,true_pairs=true,pilot_design='Same frozen random180leaves plus planted true pair if absent on both plant and its strictnull. True-leaf injection is exposed diagnostic; random-sample price reported separately. Incomplete census has no global top1or gate credit.',pass_rule='At least1/2global top1s meets1007/1027plus exact physical legal-key re-encryption and residual equivalence; no readable strictnull; one parent+fournull729trees two-worker measured/extrapolated price <=4500seconds. Capped census prevents global top1.',stage3_rule='Fresh4reservedbooks with hidden random naming;>=3/4owner-rule exact re-encryption+certifiedresiduals, all strictnulls unreadable; seal outputs before answers. Capped calls unresolved.',Eye='No Eye or Eye-parent-null input read/hash before Stage4pushedfreeze, and only after freshgatepass.',circuit_AST_equal=True,implementation=[pin(ROOT/'scripts'/p)for p in ['op1099_solver.py','op1099_models.py','op1099_leaf.py','op1099_controls.py','op1099_pilot.py']]))
 clock('stage1_complete');checkpoint('stage1 controls and frozen729leaf selector procedure')

def run(i):
 clock('stage2_pilot_before',case=i);f=read(R/'OPENPAIR1099.json');sample=f['random_sample'];true=f['true_pairs'][i];pairs=sample+([]if true in sample else[true]);seals=[]
 for kind in ['plant','null']:
  x=read(G/f'inputs/pilot{i}_{kind}.json');rows=[]
  for j,pair in enumerate(pairs):
   q=leaf(x['recipe'],x['ciphertext'],pair,f'pilot{i}_{kind}_{j:03d}',f['leaf_cap_seconds'],f['class_cap']);q['random_sample']=j<180;q['true_pair']=pair==true;rows.append(q)
   write(G/f'pilot{i}_{kind}_progress.json',dict(rows=rows))
  top=global_top(rows);p=G/f'pilot{i}_{kind}_sealed.json';write(p,dict(case=i,kind=kind,rows=rows,global_selection=top));seals.append(dict(case=i,kind=kind,output=pin(p)))
 write(R/f'PILOT{i}_OUTPUT_SEAL1099.json',dict(before_grading=True,rows=seals));clock('stage2_pilot_complete',case=i)

def grade():
 clock('stage2_grade_before');results=[]
 for i in range(2):
  a=read(G/f'answers/pilot{i}.json')
  for z in read(R/f'PILOT{i}_OUTPUT_SEAL1099.json')['rows']:
   assert sha(ROOT/z['output']['path'])==z['output']['sha256'];o=read(ROOT/z['output']['path']);rr=o['rows'];s=o['global_selection'];times=[r['call']['seconds']for r in rr if r['random_sample']]
   selected=s['top'];correct=None;valid=None
   if selected:
    w=read(ROOT/selected['output']['path'])['witnesses'][selected['index']];correct=sum(x==y for p,q in zip(w['text'],a['plaintext'])for x,y in zip(p,q))if z['kind']=='plant'else None
    packet=read(G/f'inputs/pilot{i}_{z["kind"]}.json');valid=encode(packet['recipe'],w['text'],w['naming'],w['classmap'])==packet['ciphertext']
   true_row=next(r for r in rr if r['true_pair']);ranks=s['leaf_ranks'];tr=next((j+1 for j,r in enumerate(ranks)if r['pair']==true_row['pair']),None)
   results.append(dict(case=i,kind=z['kind'],sample_leaves=180,extra_true_leaf=len(rr)-180,leaves=len(rr),empty=sum(r['status']=='EMPTY'for r in rr),legal_complete=sum(r['status']=='SELECTED'for r in rr),capped=sum(r['status']=='UNRESOLVED'for r in rr),observed_witnesses=sum(r['classes']for r in rr),census_sizes=collections.Counter(r['classes']for r in rr),true_leaf_status=true_row['status'],true_leaf_rank=tr,true_leaf_classes=true_row['classes'],global_top1_correct=correct if s['complete']else None,best_completed_leaf_correct=correct,reencrypts=valid,owner_recovery=bool(s['complete']and correct is not None and correct>=1007 and valid),runner_up_gap=s['gap'],null_top_score=selected['score']if selected and z['kind']=='null'else None,mean_random_leaf_seconds=sum(times)/len(times),random_tree_extrapolation_seconds=729*sum(times)/len(times),random_sampling_standard_error=(sum((v-sum(times)/len(times))**2 for v in times)/(len(times)-1))**.5/(len(times)**.5),seal=z['output']))
 plants=[r for r in results if r['kind']=='plant'];nulls=[r for r in results if r['kind']=='null'];price=(max(r['random_tree_extrapolation_seconds']for r in plants)+4*max(r['random_tree_extrapolation_seconds']for r in nulls))/2
 passed=sum(r['owner_recovery']for r in plants)>=1 and not any(r['observed_witnesses']for r in nulls)and price<=4500
 write(R/'PILOT1099.json',dict(status='PASS'if passed else'PAIR_WALL',rows=results,owner_successes=sum(r['owner_recovery']for r in plants),global_top1_accuracy='UNRESOLVED when any leaf census incomplete or leaf unsampled; not assigned0characteraccuracy.',price_one_parent_four_null_trees_two_workers_seconds=price,price_extrapolation=True,price_basis='Random180leaves per case only; maximum plant and null per-leaf means times729; two-worker total/2. Timing extrapolation, not completion claim or universal bound.',priced_within75minutes=price<=4500,null_readability='No emitted text'if not any(r['observed_witnesses']for r in nulls)else'REQUIRES_SEMANTIC_REVIEW',passed=passed,next_stage='3'if passed else'2b',gate_not_run=not passed,Eye_unopened=True))
 clock('stage2_complete',passed=passed,price=price);checkpoint('stage2 sampled leaf census power and price')
if __name__=='__main__':
 if sys.argv[1]=='run':run(int(sys.argv[2]))
 else:globals()[sys.argv[1]]()
