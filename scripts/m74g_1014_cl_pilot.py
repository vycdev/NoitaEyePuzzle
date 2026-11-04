"""Two fresh form-shaped synthetic plants/family for CL211 development power."""
from m74g_1014_common import *
import m74g_1014_plants as plant
from m74g_1014_forms import FAMILIES
from m74g_1014_gate import certify
from m74g_1014_cl_search import call

def main():
 clock('stage3_cl_power_before');assert read(R/'CL_FREEZE_PUSHED1014.json')['pushed_before_plants'];freeze=read(R/'CL_MENU_FREEZE1014.json');results=[]
 books=[b for b in read(ROOT/'results/marathon74_1012_20261104/POWER_BOOKS1012.json')['books']if b['A']==27]
 for j,f in enumerate(FAMILIES):
  clock('stage3_cl_family_before',family=f['id']);path=G/f'CL_menu_{f["id"]}_A27.json';assert sha(path)==next(m['sha256']for m in freeze['menus']if m['family']==f['id'])
  menu=read(path);es=sum([menu[k]for k in ['real','D1','D2']],[]);contexts=[]
  for i,rank in enumerate([0,len(menu['real'])-1]):
   b=books[i];source=(ROOT/b['path']).read_text();ans,ct=plant.menu_plant(menu['real'][rank],source,27,1014200000+j*100+i,model='CL')
   ans.update(book=b['book'],truth_entry=menu['real'][rank]['id']);name=f'CL_POWER_{f["id"]}_p{i}'
   write(G/'inputs'/(name+'.json'),dict(ct=ct));write(G/'answers'/(name+'.json'),ans);contexts.append(dict(name=name,ct=ct,calls=[]))
  write(R/f'CL_POWER_INPUT_SEAL_{f["id"]}_1014.json',dict(inputs={c['name']:sha(G/'inputs'/(c['name']+'.json'))for c in contexts},answers={c['name']:sha(G/'answers'/(c['name']+'.json'))for c in contexts}))
  for c in contexts:
   for k,e in enumerate(es):
    if elapsed()+MACHINE_ALLOWANCE+60+1500>=12000:c['time_limited']=True;break
    s,hs,ss=call(f'{c["name"]}_{k:03}',c['ct'],e,27);c['calls'].append(dict(rank=k,entry=e['id'],kind=e['kind'],summary=s,physical=[s['name']],witnesses=len(hs)))
   print(c['name'],len(c['calls']),flush=True)
  seals=[dict(name=n,sha256=sha(G/'outputs'/(n+'.jsonl')))for c in contexts for q in c['calls']for n in q['physical']]
  write(R/f'CL_POWER_OUTPUT_SEAL_{f["id"]}_1014.json',dict(outputs=seals,digest=digest(seals),sealed_before_answers=True))
  grades=[];wrong_keys=0;caps=0
  for c in contexts:
   ans=read(G/'answers'/(c['name']+'.json'));hs=[]
   for q in c['calls']:
    for n in q['physical']:hs +=[json.loads(s)for s in(G/'outputs'/(n+'.jsonl')).read_text().splitlines()][:-1]
    if q['entry']!=ans['truth_entry']:wrong_keys+=q['witnesses']
    caps+=not q['summary']['exhaustive']
   hs.sort(key=lambda h:(h['w'],h['q']));sel=hs[0]if hs else None;g=certify(sel,ans,c['ct'],27,'CL');g.update(name=c['name'],book=ans['book'],logical_calls=len(c['calls']),truth_entry=ans['truth_entry']);grades.append(g)
  passed=all(g['exact']for g in grades)and not wrong_keys and not caps and all(len(c['calls'])==len(es)for c in contexts)
  out=dict(family=f['id'],passed=passed,plants=grades,wrong_keys=wrong_keys,caps=caps,menu=len(es),calls=sum(len(c['calls'])for c in contexts));results.append(out)
  write(G/f'CL_POWER_CONTEXTS_{f["id"]}_1014.json',contexts);write(R/'CL_POWER1014.json',dict(families=results,complete=len(results)==8));clock('stage3_cl_family_done',family=f['id'],passed=passed,correct=[g['correct']for g in grades])
 clock('stage3_cl_power_complete',passed=sum(x['passed']for x in results))
if __name__=='__main__':main()
