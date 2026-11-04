"""Rebuild owned synthetic packets and CL menus; no search or Eye access."""
from m74g_1014_common import *
import m74g_1014_common as common
import m74g_1014_gate as gate
import m74g_1014_plants as plant
import m74g_1014_nulls as nulls
import m74g_1014_cl_freeze as clfreeze
import shutil

def main():
 original_R=R;original_G=G;scope=G/('regenerate_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%f'));gg=scope/'generated'
 for n in ['inputs','outputs','answers','books','tables','tmp','cache']:(gg/n).mkdir(parents=True,exist_ok=True)
 for f in original_G.glob('menu_*_A*.json'):shutil.copyfile(f,gg/f.name)
 for f in ['null1004.dylib']:shutil.copyfile(original_G/f,gg/f)
 for mod in [common,gate,plant,nulls,clfreeze]:mod.R=scope;mod.G=gg
 clfreeze.main();freeze=read(original_R/'CL_MENU_FREEZE1014.json')
 for m in freeze['menus']:assert sha(gg/f'CL_menu_{m["family"]}_A27.json')==m['sha256']
 matched=[];answers=[];rebuilt_nulls=[]
 books=read(original_R/'RESERVATIONS1014.json')['books']
 for A in [27,30]:
  es=gate.entries(A);real=[e for e in es if e['kind']=='real']
  for i,b in enumerate([b for b in books if b['A']==A]):
   src=(ROOT/b['path']).read_text();assert hashlib.sha256(src.encode()).hexdigest()==b['normalized_sha256']
   hidden=random.Random(1012300000+10000*A+i).randrange(len(real));ans,ct=plant.menu_plant(real[hidden],src,A,1012310000+10000*A+i);ans.update(book=b['book'],truth_entry=real[hidden]['id']);name=f'GATE_A{A}_p{i}'
   for d,obj in [('inputs',dict(ct=ct)),('answers',ans)]:
    p=gg/d/(name+'.json');write(p,obj);assert sha(p)==sha(original_G/d/(name+'.json'))
   matched.append(name)
   nul,cert=nulls.generate(ct,1012500000+10000*A+i,extra_pairs=plant.PAIRS);assert cert['label']=='NULL_CERTIFIED';name=f'GATE_A{A}_n{i}';p=gg/'inputs'/(name+'.json');write(p,dict(ct=nul));assert sha(p)==sha(original_G/'inputs'/(name+'.json'));rebuilt_nulls.append(name)
 powerbooks=[b for b in read(ROOT/'results/marathon74_1012_20261104/POWER_BOOKS1012.json')['books']if b['A']==27]
 for j,f in enumerate(clfreeze.FAMILIES):
  m=read(gg/f'CL_menu_{f["id"]}_A27.json')
  for i,rank in enumerate([0,len(m['real'])-1]):
   b=powerbooks[i];ans,ct=plant.menu_plant(m['real'][rank],(ROOT/b['path']).read_text(),27,1014200000+j*100+i,model='CL');ans.update(book=b['book'],truth_entry=m['real'][rank]['id']);name=f'CL_POWER_{f["id"]}_p{i}'
   for d,obj in [('inputs',dict(ct=ct)),('answers',ans)]:
    p=gg/d/(name+'.json');write(p,obj);assert sha(p)==sha(original_G/d/(name+'.json'))
   matched.append(name)
 write(original_R/'REGENERATION1014.json',dict(passed=True,scope=str(scope.relative_to(ROOT)),CL_menus=8,synthetic_plants=len(matched),matched_nulls=len(rebuilt_nulls),all_menu_input_answer_hashes_match=True,solver_calls=0,eye_access=False,gate_credit=False))
 print(canon(read(original_R/'REGENERATION1014.json')),flush=True)
if __name__=='__main__':main()
