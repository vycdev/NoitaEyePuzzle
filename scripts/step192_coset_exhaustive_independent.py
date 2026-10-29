"""Post-target synthetic-only audit; never opens target files."""
import ast, itertools, json, sys, time
from pathlib import Path
sys.path.insert(0,'scripts')
import step192_coset as orig
# Load only the independently authored function, not that file's target replay.
source=Path('scripts/step192_coset_independent.py').read_text()
tree=ast.parse(source)
f=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='independent')
namespace={'K':(-5,1,2,8)}
exec(compile(ast.Module(body=[f],type_ignores=[]),'independent_function','exec'),namespace)
independent=namespace['independent']
start=time.monotonic(); results={}
for n in (3,4):
 perms=list(itertools.permutations(range(n)))
 domains=[list(range(n)) if i%2==0 else list(range(n-1)) for i in range(4)]
 count=0; noncommuting=0
 for h in perms:
  for g in perms:
   ms=orig.maps(h,g,domains); a=orig.engine(ms); b=independent(ms)
   assert not b['certificate_exists'] and not a['certificate'] and b['counts']==a['counts']
   noncommuting+=any(orig.compose(ms[i],ms[j])!=orig.compose(ms[j],ms[i]) for i,j in itertools.combinations(range(4),2))
   count+=1
 results[str(n)]={'positive_pairs':count,'unequal_partial_composition_dictionaries':noncommuting,'false_rejections':0,'engine_and_independent_count_agreement':count}
perms=list(itertools.permutations(range(3)))
feasible={tuple(tuple(m[x] for x in range(3)) for m in orig.maps(h,g,[range(3)]*4)) for h in perms for g in perms}
counts={'feasible_accepted':0,'feasible_rejected':0,'infeasible_rejected':0,'infeasible_unresolved':0,'engine_agreement':0}
for p in itertools.product(perms,repeat=4):
 ms=[dict(enumerate(m)) for m in p]; z=independent(ms); old=orig.engine(ms)
 assert z['certificate_exists']==bool(old['certificate']) and z['counts']==old['counts']
 counts['engine_agreement']+=1
 valid=p in feasible
 key=('feasible_' if valid else 'infeasible_')+('rejected' if z['certificate_exists'] else ('accepted' if valid else 'unresolved'))
 counts[key]+=1
assert counts['feasible_rejected']==0 and counts['feasible_accepted']==36
results['all_full_n3']=counts
# Full maps make both compositions defined everywhere: genuine noncommutation.
h=(1,0,2);g=(1,2,0);ms=orig.maps(h,g,[range(3)]*4)
a=orig.compose(ms[2],ms[0]);b=orig.compose(ms[0],ms[2]);x=0
assert a[x]==2 and b[x]==1 and not independent(ms)['certificate_exists']
results['noncommuting_full_coset_witness']={'h':h,'g':g,'map_indices_1_based':[1,3],'start':x,'first_then_second':a[x],'second_then_first':b[x],'general_certificate':None}
results['seconds']=time.monotonic()-start
results['scope']='synthetic-only post-target validation; no target access or target-screen rerun'
Path('results/w1_e2_coset_certificate_screen_20261029/INDEPENDENT_EXHAUSTIVE.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
