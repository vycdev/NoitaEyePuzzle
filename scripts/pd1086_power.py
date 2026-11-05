from pd1086_solver import *
from pd1086_source import make_null

def main():
 clock('stage2_power_before');assert read(R/'CONTROLS1086.json')['status']=='PASS';proposals=read(R/'PROPOSALS1086.json');rows=[]
 write(R/'POWER_FREEZE1086.json',dict(before_any_recovery_plant=True,recipes=proposals['kept'],cases='Exactly first two frozen development cases per admitted recipe and two strict1084block nulls, seeds1086030000+100*menuindex+case. No plant redraw.',cap_seconds=120,class_cap=65536,pass_rule='Both development plants and both block nulls must finish; each null <=1class. Completed null with>1class becomes NULL_LOOSE and requires a newly frozen certified bestfirst. A capped call yields UNRESOLVED with no gate or Eye credit.',null='Unchanged1084locked-span4characterblockkernel; known-class parent plaintext excluded by one canonical physical encoding and a conflicting partial naming. H27power null has parent exclusion pending full exact census; no supplied Hmap is used in free recovery.',source=pin(ROOT/'scripts/pd1086_search.cpp'),binary=pin(G/'search')));checkpoint('freeze two plant two strict null power check')
 for ri,name in enumerate(proposals['kept']):
  row=next(r for r in proposals['rows']if r['recipe']==name);m=recipe(name);calls=[]
  for k,dev in enumerate(row['cases'][:2]):
   if 'artifact'not in dev:calls.append(dict(case=k,kind='plant',status='SOURCE_CONSTRUCTION_FAILED'));continue
   saved=read(ROOT/dev['artifact']['path']);ct=saved['ciphertext'];seed=1086030000+100*[m['name']for m in MENU].index(name)+k;child,cert=make_null(m,ct,seed,truth=None if m['rule']=='unknown'else saved['plaintext']);ip=G/f'inputs/power_{name}_null{k}.json';write(ip,dict(ciphertext=child));cp=R/f'{name}_power_NULLCERT{k}_1086.json';write(cp,cert)
   for kind,data in [('plant',ct),('null',child)]:
    obj,call=solve(m,data,f'power_{name}_{kind}{k}');calls.append(dict(case=k,kind=kind,status=obj['status'],classes=len(obj['witnesses']),metrics={key:obj[key]for key in ['nodes','action_leaves','position_matchings','max_processed_trie_nodes','max_singleton_names','max_branch_depth','trie_nodes','observed_glyphs','seconds']},call=call,development=dev['artifact']if kind=='plant'else pin(ip)))
  complete=all(c['status']=='COMPLETE'for c in calls)and len(calls)==4;loose=any(c['kind']=='null'and c.get('classes',0)>1 for c in calls);verdict='UNRESOLVED'if not complete else'NULL_LOOSE'if loose else'POWER_PASS';rows.append(dict(recipe=name,verdict=verdict,calls=calls));write(R/'POWER1086.json',dict(rows=rows,kept=[r['recipe']for r in rows if r['verdict']=='POWER_PASS'],all_recipes_finished=len(rows)==len(proposals['kept']),capped_is_not_exclusion=True));clock('stage2_recipe_checkpoint',recipe=name,verdict=verdict);checkpoint(f'{name} exact recovery power {verdict}')
 clock('stage2_complete',ready=[r['recipe']for r in rows if r['verdict']=='POWER_PASS']);checkpoint('record complete synthetic power outcomes')
if __name__=='__main__':main()
