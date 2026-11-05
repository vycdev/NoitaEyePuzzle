from pd1086_reach_solver import *

def main():
 clock('stage2_reach_power_before');proposals=read(R/'PROPOSALS1086.json');rows=[];assert read(R/'CONTROLS_REACH1086.json')['status']=='PASS'
 write(R/'POWER_REACH_FREEZE1086.json',dict(before_any_recovery_plant=True,cap_seconds=120,class_cap=65536,recipes=proposals['kept'],cases='Exactly same2developmentparentsand2strictblocknullsasbaseline,withoutregenerationorregrading. Engineering only.',implementation=pin(R/'IMPLEMENTATION_REACH1086.json'),baseline=pin(R/'POWER1086.json'),success='Bothparentsandbothnullsfinish;eachnull<=1class. AnycapUNRESOLVED,completednull>1NULL_LOOSErequiresnewbestfirstfreeze.'));checkpoint('freeze stronger engine on unchanged development packets')
 baseline=read(R/'POWER1086.json')
 for row in baseline['rows']:
  m=recipe(row['recipe']);calls=[]
  for c in row['calls']:
   if clock('reach_power_stage_budget',recipe=m['name'])+120>5400:
    calls.append(dict(case=c['case'],kind=c['kind'],status='UNRESOLVED_STAGE2_TIME_LIMIT',classes=None,blocker='90minute stage2 deadline cannot fit the next frozen120secondcall'));continue
   if c['kind']=='plant':data=read(ROOT/c['development']['path'])['ciphertext']
   else:data=read(ROOT/c['development']['path'])['ciphertext']
   obj,call=solve(m,data,f'reach_power_{m["name"]}_{c["kind"]}{c["case"]}');calls.append(dict(case=c['case'],kind=c['kind'],status=obj['status'],classes=len(obj['witnesses']),metrics={key:obj[key]for key in ['nodes','action_leaves','position_matchings','max_processed_trie_nodes','max_singleton_names','max_branch_depth','trie_nodes','observed_glyphs','seconds']},call=call,development=c['development']))
  complete=all(c['status']=='COMPLETE'for c in calls)and len(calls)==4;loose=any(c['kind']=='null'and (c.get('classes')or 0)>1 for c in calls);verdict='UNRESOLVED'if not complete else'NULL_LOOSE'if loose else'POWER_PASS';rows.append(dict(recipe=m['name'],verdict=verdict,calls=calls));write(R/'POWER_REACH1086.json',dict(rows=rows,kept=[r['recipe']for r in rows if r['verdict']=='POWER_PASS'],all_recipes_finished=len(rows)==len(baseline['rows']),capped_is_not_exclusion=True));clock('stage2_reach_recipe_checkpoint',recipe=m['name'],verdict=verdict);checkpoint(f'{m["name"]} future occurrence power {verdict}')
 clock('stage2_reach_complete',ready=[r['recipe']for r in rows if r['verdict']=='POWER_PASS']);checkpoint('record stronger exact engine power outcomes')
if __name__=='__main__':main()
