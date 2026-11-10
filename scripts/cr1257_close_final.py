"""Exact closure prices with an independently replayed minimum-touch lemma."""
from cr1257_sat import *

def lower_lemma(inst,q):
 release=q['drop_as_whole_literal_flags'];
 # Independently prove minimum cardinality and uniqueness of its touched set.
 clauses=[v['not_all']for v in q['copy_flag_clauses']];nwin=len(inst.ws);ids={w['id']:k+1 for k,w in enumerate(inst.ws)}
 from pysat.card import CardEnc
 hard=[[ids[w]for w in c]for c in clauses]
 for bound,extra in ((len(release)-1,[]),(len(release),[[ids[w]for w in ids if w not in release]])):
  enc=CardEnc.atmost(list(ids.values()),bound=bound,top_id=nwin)
  with Minisat22(bootstrap_with=hard+enc.clauses+extra)as sat:assert not sat.solve(),'MINIMUM_TOUCH_LEMMA_NOT_PROVED'
 backbone=set(q['literal_compatible_backbone']);allowed=[]
 for flag in release:
  aa=[a for a,v in enumerate(inst.atoms)if v['window']==flag];others={a for a,v in enumerate(inst.atoms)if v['window']not in backbone|{flag}};vv=[]
  for a in aa:
   if inst.oracle(others|{a},0)['close']:vv.append(a)
  allowed.append(vv)
 # Exhaust every offset combination, without relying on the earlier failed
 # chosen branch. If any window needs two cells, the lower bound also rises.
 combinations=math.prod(map(len,allowed));passed=[]
 for edits in itertools.product(*allowed):
  if inst.oracle(set(edits),0)['close']:passed.append(list(edits))
 assert not passed,'SINGLE_SPLIT_MINIMUM_NOW_FEASIBLE'
 return dict(minimum_touched_windows=len(release),unique_minimum_touch_set=release,conditional_one_split_atoms=allowed,exhaustive_combinations=combinations,joint_feasible=passed,proven_split_lower=len(release)+1,reason='Every repair touches a hitting set of the complete1251 conflict clauses; the unique minimum touch set is the recorded whole-window release. At that cost each touched window has exactly one split. All individually feasible offsets with the other backbone intact are exhaustively enumerated; no joint combination survives.')

def run():
 clock('stage1_closure_final_before');assert read(R/'CORRECTNESS_SAT.json')['all_passed'];ws,contract=geometry();rows=[];lemmas=[]
 for tag in ('S3','U'):
  q=contract[tag];inst=Instance(eye(),ws[:18 if tag=='S3'else 29],q['background']);lemma=lower_lemma(inst,q);lemmas.append(dict(tag=tag,**lemma));dump('MINIMUM_TOUCH_LEMMA',dict(rows=lemmas))
  for drops in (True,False):
   minimum=len(q['drop_as_whole_literal_flags'])if drops else lemma['proven_split_lower'];initial=[]
   for p in (G/f'eye_{tag}_close_{drops}.json',G/f'eye_v2_{tag}_close_{drops}.json'):
    if p.exists():initial.extend(read(p)['cut_supports'])
   out=inst.solve('close',drops,cap=1200,minimum=minimum,window_conflicts=[v['not_all']for v in q['copy_flag_clauses']],initial=initial,verbose=True);write(G/f'eye_final_{tag}_close_{drops}.json',out)
   row=dict(tag=tag,drops_allowed=drops,result=compact(out),edit_cells=[inst.atoms[a]for a in out.get('edits',[])]);rows.append(row);dump('EYE_CLOSE_FINAL',dict(rows=rows));clock('stage1_closure_final_checkpoint',tag=tag,drops=drops,status=out['status'],lower=out['lower'],upper=out['upper'])
 clock('stage1_closure_final_complete')
if __name__=='__main__':run()
