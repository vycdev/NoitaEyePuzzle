"""Frozen two-plant/family exact-consumer power test; synthetic inputs only."""
from m74_1012_common import *
from m74_1012_forms import FAMILIES
from m74_1012_plants import menu_plant
from m74_1012_search import ladder

def main():
 clock('stage2_power_before');marker=R/'PROPOSALS_PUSHED1012.json';assert read(marker)['pushed_before_any_pilot']
 freeze=read(R/'MENU_FREEZE1012.json');books=read(R/'POWER_BOOKS1012.json')['books'];allresults=[]
 for A in [27,30]:
  for j,f in enumerate(FAMILIES):
   clock('stage2_power_family_before',A=A,family=f['id'])
   mpath=G/f'menu_{f["id"]}_A{A}.json';assert sha(mpath)==next(x['sha256']for x in freeze['menus']if x['A']==A and x['family']==f['id'])
   menu=read(mpath);contexts=[]
   for i,truth in enumerate([0,23]):
    seed=1012200000+A*10000+j*100+i;book=[b for b in books if b['A']==A][i];source=(ROOT/book['path']).read_text()
    ans,ct=menu_plant(menu['real'][truth],source,A,seed);ans.update(book=book['book'],truth_entry=menu['real'][truth]['id'])
    name=f'POWER_A{A}_{f["id"]}_p{i}';write(G/'inputs'/(name+'.json'),dict(ct=ct));write(G/'answers'/(name+'.json'),ans)
    contexts.append(dict(name=name,ct=ct,truth=truth,answer=G/'answers'/(name+'.json'),calls=[]))
   write(R/f'POWER_INPUT_SEAL_{f["id"]}_A{A}_1012.json',dict(plants=[dict(name=c['name'],input_sha256=sha(G/'inputs'/(c['name']+'.json')),answer_sha256=sha(c['answer']))for c in contexts],menu_sha256=sha(mpath)))
   # All outputs for both plants seal before opening an evaluator answer.
   failure=None
   for i,c in enumerate(contexts):
    for kind in ['real','D1','D2']:
     for k,e in enumerate(menu[kind]):
      s,hs,ss=ladder(f'{c["name"]}_{kind}_{k:03}',c['ct'],e,A)
      c['calls'].append(dict(kind=kind,rank=k,summary=s,physical=[z['name']for z in ss],witnesses=len(hs)))
      istruth=kind=='real'and k==c['truth']
      if not istruth and (hs or not s['exhaustive']):failure=dict(reason='wrong-field/decoy key'if hs else'negative cap',plant=i,kind=kind,rank=k);break
      if istruth and not hs:failure=dict(reason='truth no witness after cap ladder',plant=i,kind=kind,rank=k);break
     if failure:break
    if failure:break
   seal=[dict(name=z['name'],sha256=z['output_sha256'])for c in contexts for q in c['calls']for z in [readlast(n)for n in q['physical']]]
   write(R/f'POWER_OUTPUT_SEAL_{f["id"]}_A{A}_1012.json',dict(outputs=seal,digest=digest(seal),sealed_before_grade=True))
   grade=[]
   for c in contexts:
    ans=read(c['answer']);truthcalls=[q for q in c['calls']if q['kind']=='real'and q['rank']==c['truth']];hs=[]
    for q in truthcalls:
     for n in q['physical']:hs +=[json.loads(s)for s in(G/'outputs'/(n+'.jsonl')).read_text().splitlines()][:-1]
    selected=hs[0]if hs else None;correct=sum(a==b for x,y in zip(selected['text'],ans['text'])for a,b in zip(x,y))if selected else 0
    grade.append(dict(name=c['name'],correct=correct,exact=correct==1027,logical_calls=len(c['calls']),physical_calls=sum(len(q['physical'])for q in c['calls']),truth_witnesses=len(hs)))
   passed=not failure and all(g['exact']for g in grade)and all(len(c['calls'])==51 for c in contexts)
   out=dict(A=A,family=f['id'],passed=passed,plants=grade,failure=failure or(None if passed else dict(reason='selected text not exact')),planned_logical_calls=102,finished_logical_calls=sum(len(c['calls'])for c in contexts),early_stop='first demonstrated family failure; no remaining call needed to establish drop'if failure else None)
   allresults.append(out);write(R/'POWER1012.json',dict(families=allresults,complete=len(allresults)==16));print(canon(out),flush=True)
   clock('stage2_power_family_after',A=A,family=f['id'],passed=passed)
 clock('stage2_power_complete',passed=sum(x['passed']for x in allresults))

def readlast(name):
 return next(json.loads(s)for s in(G/'CALLS1012.jsonl').read_text().splitlines()if json.loads(s)['name']==name)
if __name__=='__main__':main()
