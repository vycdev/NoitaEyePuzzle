import sys;sys.dont_write_bytecode=True
from cl1035_common import *
def run():
 clock('stage2_anatomy');l=read(R/'LADDER1035.json');full=read(l['full_details']['path'])if 'full_details'in l else l;details=[]
 for g,a in zip(full['grades'],full['allocation']):
  s=g['summary'];roots=s['root_stats'];visited=sum(r['evaluations']>0 for r in roots);true=a['true_root_stats']
  details.append(dict(cell=g['cell'],plant=g['plant'],surviving_roots=len(roots),visited_roots=visited,visited_fraction=visited/max(1,len(roots)),true_root_rank=a['true_root_rank'],true_root_evaluations=true['evaluations']if true else 0,true_root_seconds=true['seconds']if true else 0,true_root_slices=true['slices']if true else 0,true_root_repairs=true.get('repairs',0)if true else 0,true_root_slice_share=a['true_root_slice_share'],correct=g['correct'],exact=g['exact'],emissions=g['emissions'],keyword_visits=s['words'],best_physical_depth=s['best_depth'],anneal_evaluations=s['anneal_evaluations'],repairs=s['repairs'],repair_proposals=s['repair_proposals'],repair_improvements=s['repair_improvements'],forced_name_violations=s['repair_forced_violations']))
 cells={}
 for cell in sorted({x['cell']for x in details}):
  group=[x for x in details if x['cell']==cell];cells[cell]=dict(calls=len(group),true_roots_never_visited=sum(x['true_root_evaluations']==0 for x in group),max_roots=max(x['surviving_roots']for x in group),min_roots=min(x['surviving_roots']for x in group),full_domain_enumerations=sum(x['keyword_visits']==531441 for x in group),emissions=sum(x['emissions']for x in group),repair_proposals=sum(x['repair_proposals']for x in group),forced_name_violations=sum(x['forced_name_violations']for x in group))
 write(R/'ANATOMY1035.json',dict(status='POST_SEAL_NO_RETUNING',cells=cells,calls=details,interpretation='A capped fit earns no owner recovery and is UNKNOWN for model exclusion. Unvisited true roots measure allocation failure; visits without a full legal text measure remaining continuation failure. Root survival is only necessary legality.'))
 print(json.dumps(cells),flush=True)
 if l['status']!='PASS':
  reason=f'The frozen exposed ladder for the actual 32-letter crib requires 5/6 recoveries; it achieved {l["passed"]}/6. The explicit owner/orchestrator stop rule forbids the fresh gate and fitted Eye run.'
  write(R/'GATE1035.json',dict(status='NOT_RUN_STAGE2_PREREQUISITE_FAILED',reason=reason,owner_gate_calls=0,gate_books_planted=0,positive_calls=0,negative_calls=0,prior151letter_gate_not_reusable=True))
  write(R/'EYE_RUN1035.json',dict(status='NOT_RUN_RECOVERY_GATE_NOT_REACHED',reason=reason,eye_fitted_calls=0,null_fitted_calls=0,emissions=0))
  write(R/'REQUEST_DRAFT_1035.json',dict(status='BLOCKED_CURRENT_PREREQUISITE',submitted=False,reason=reason,eye_survivor_entries=218,matched_null_entries=218,pending_fit_calls=436,nominal_native_seconds=436*300,maximum_future_eye_machine_minutes=40,solver=pin(G/'portfolio'),source=pin(ROOT/'scripts/cl1035_portfolio.cpp'),model=pin(H13/'generated/models/A27_order5.bin'),census=pin(R/'EYE_CENSUS1035.json'),census_protocol=pin(R/'CENSUS_PROTOCOL1035.json'),ladder=pin(R/'LADDER1035.json'),kill_resume='No fit submitted or started;passing a newly frozen prerequisite and one fresh gate is required;no retry or tuning on this sealed suite;future queue nulls first and only untouched calls;40machine-minute limit with unrun calls retained as draft'))
if __name__=='__main__':run()
