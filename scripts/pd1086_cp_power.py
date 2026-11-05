from pd1086_cp_solver import *
from pd1086_source import make_null

def main():
 clock('stage2_cp_power_before');proposals=read(R/'PROPOSALS1086.json');rows=read(R/'POWER_CP1086.json')['rows']if(R/'POWER_CP1086.json').exists()else[];assert read(R/'CONTROLS_REACH1086.json')['status']=='PASS'
 write(R/'POWER_CP_FREEZE1086.json',dict(before_any_recovery_plant=True,cap_seconds=120,class_cap=65536,recipes=proposals['kept'],cases='First2frozendevelopmentparentsperrecipe;strict1084nullseeds1086030000+100*menuindex+case. Completedbaselineinputsexactlyreused;othernullsgeneratedonceunderthesamepreviouslyfrozenlaw.',implementation=pin(R/'IMPLEMENTATION_CP1086.json'),baseline=pin(R/'POWER1086.json'),baseline_status=pin(R/'REACH_RETIREMENT1086.json'),success='Bothparentsandbothnullsfinish;eachnull<=1class. AnycapUNRESOLVED,completednull>1NULL_LOOSErequiresnewbestfirstfreeze.'));checkpoint('freeze swap circuit on unchanged development source law')
 inputs=[]
 for name in proposals['kept']:
  row=next(r for r in proposals['rows']if r['recipe']==name);m=recipe(name)
  for k,dev in enumerate(row['cases'][:2]):
   saved=read(ROOT/dev['artifact']['path']);ip=G/f'inputs/power_{name}_null{k}.json';cp=R/f'{name}_power_NULLCERT{k}_1086.json'
   if not ip.exists():
    seed=1086030000+100*[z['name']for z in MENU].index(name)+k;child,cert=make_null(m,saved['ciphertext'],seed,truth=None if m['rule']=='unknown'else saved['plaintext']);write(ip,dict(ciphertext=child));write(cp,cert)
   inputs.append(dict(recipe=name,case=k,plant=dev['artifact'],null=pin(ip),certificate=pin(cp)))
 write(R/'POWER_CP_INPUT_SEAL1086.json',dict(rows=inputs,before_calls=True));checkpoint('seal all exact power inputs before swap circuit')
 for name in proposals['kept']:
  if any(r['recipe']==name for r in rows):continue
  m=recipe(name);calls=[]
  for c in [r for r in inputs if r['recipe']==name]:
   for kind in ['plant','null']:
    if clock('cp_power_stage_budget',recipe=name)+120>5400:
     calls.append(dict(case=c['case'],kind=kind,status='UNRESOLVED_STAGE2_TIME_LIMIT',classes=None,blocker='90minute stage2 deadline cannot fit the next frozen120secondcall'));continue
    data=read(ROOT/c[kind]['path'])['ciphertext'];obj,call=solve(m,data,f'cp_power_{name}_{kind}{c["case"]}');calls.append(dict(case=c['case'],kind=kind,status=obj['status'],classes=len(obj['witnesses']),metrics={key:obj[key]for key in ['nodes','action_leaves','position_matchings','max_processed_trie_nodes','max_singleton_names','max_branch_depth','trie_nodes','observed_glyphs','seconds']},call=call,development=c[kind]))
  complete=all(c['status']=='COMPLETE'for c in calls)and len(calls)==4;loose=any(c['kind']=='null'and(c.get('classes')or 0)>1 for c in calls);verdict='UNRESOLVED'if not complete else'NULL_LOOSE'if loose else'POWER_PASS';rows.append(dict(recipe=name,verdict=verdict,calls=calls));write(R/'POWER_CP1086.json',dict(rows=rows,kept=[r['recipe']for r in rows if r['verdict']=='POWER_PASS'],all_recipes_finished=len(rows)==len(proposals['kept']),capped_is_not_exclusion=True));clock('stage2_cp_recipe_checkpoint',recipe=name,verdict=verdict);checkpoint(f'{name} swap circuit power {verdict}')
 clock('stage2_cp_complete',ready=[r['recipe']for r in rows if r['verdict']=='POWER_PASS']);checkpoint('record swap circuit power outcomes')
if __name__=='__main__':main()
