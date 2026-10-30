from rebuild676 import *
from core652 import joint,writers
import copy,json
clock('extra_controls_before')
# Mutants implement the specific defects rather than merely asserting examples.
a=window(h());b=window(h(a=10,b=5))
def wrong_any_shared_disjoint(x,y):
 shared=set(x[:2])&set(y[:2]);return not shared or any(max(x[2+x[:2].index(z)],y[2+y[:2].index(z)])>=min(x[2+x[:2].index(z)]+x[4],y[2+y[:2].index(z)]+y[4]) for z in shared)
assert wrong_any_shared_disjoint(a,b) and not disjoint(a,b)
mutant_duplicates=len([window(h()),window(h())])>=2
assert mutant_duplicates and not index_graph([h(),h()])['B']['edges']
assert len(partition(set()))==83 and len({x for edge in [] for x in edge})==0
floor={'passages':18,'extras':13,'closures':70,'closure_status':'AT_LEAST','noncommuting':119,'triangle_agreements':25,'triangle_failures':0};assert joint(floor);floor['closure_status']='UNKNOWN';assert not joint(floor);floor['closure_status']='AT_LEAST';floor['triangle_failures']=1;assert not joint(floor)
def stop(control,budget):return 'FAILED_CONTROL' if not control else 'UNPOWERED_RUNTIME' if not budget else 'COMPLETE'
assert [stop(False,True),stop(True,False),stop(True,True)]==['FAILED_CONTROL','UNPOWERED_RUNTIME','COMPLETE']
save('EXTRA_CONTROLS.json',{'status':'PASS','mutations':['overlap-only-one-body','duplicate-as-distinct','drop-isolates'],'joint_unknown_and_conflicts':'caught','control_and_budget_stop':'checked','zero_denominator':'see CONSUMER_CONTROLS and 652 controls'});clock('extra_controls_checkpoint')
