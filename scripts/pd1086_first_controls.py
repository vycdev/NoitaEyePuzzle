from pd1086_first_solver import *
from pd1086_census_solver import solve as census
from pd1086_controls import literal_encode

def qualify():
 clock('stage2_first_controls_before');rows=[];complete=[]
 for pattern in ['cp_oracle_*.json','cp_multi_*.json']:
  for p in sorted((G/'controls').glob(pattern)):
   x=read(p);co,cc=census(x['recipe'],x['ciphertext'],'canonical_'+p.stem,cap=30);assert co['status']=='COMPLETE'and{tuple(map(tuple,w['text']))for w in co['witnesses']}=={tuple(map(tuple,t))for t in x['expected']};complete.append(cc);expected={tuple(map(tuple,t))for t in x['expected']};o,c=solve(x['recipe'],x['ciphertext'],'first_'+p.stem,cap=30);assert o['status']=='SAT'and len(o['witnesses'])==1;w=o['witnesses'][0];assert tuple(map(tuple,w['text']))in expected;assert literal_encode(x['recipe'],w['text'],w['naming'],w['classmap'])==x['ciphertext'];rows.append(dict(label=p.stem,expected_classes=len(expected),first_witness_is_member=True,call=c))
 full=[]
 for name in ['TOPDECK','PORT7','MOD3','H27']:
  x=read(G/f'controls/full_{name}.json');co,cc=census(x['recipe'],x['ciphertext'],f'canonical_supplied_{name}',cap=30,supplied=x['naming'],given_classmap=x['classmap']);assert co['status']=='COMPLETE'and len(co['witnesses'])==1 and co['witnesses'][0]['text']==x['plaintext'];o,c=solve(x['recipe'],x['ciphertext'],f'first_supplied_{name}',cap=30,supplied=x['naming'],given_classmap=x['classmap']);assert o['status']=='SAT'and o['witnesses'][0]['text']==x['plaintext'];full.append(dict(recipe=name,correct=1027,call=c))
 relabel=[]
 for mi,name in enumerate(['TOPDECK','H27']):
  x=read(G/f'controls/cp_multi_{name}_8.json');base=read(G/f'outputs/call_first_cp_multi_{name}_8.json')['witnesses'][0]['text']
  for k in range(2):
   perm=list(range(8));random.Random(1086024000+100*mi+k).shuffle(perm);child=[[perm[g]for g in row]for row in x['ciphertext']];o,c=solve(x['recipe'],child,f'first_gauge_{name}{k}',cap=30);assert o['status']=='SAT'and o['witnesses'][0]['text']==base;relabel.append(dict(recipe=name,seed=1086024000+100*mi+k,identical_plaintext=True,call=c))
 write(R/'CONTROLS_FIRST1086.json',dict(status='PASS',membership=rows,relabeling_controls=relabel,complete_canonical_class_sets=complete,full=full,complete_class_set_parent=pin(R/'CONTROLS_CP1086.json'),sensitive_faults_parent=pin(R/'CONTROLS1086.json'),scope='First-witnessmodediffersonlybyreturningafterthefirstexactmodel;positivetotalclassesunknown. Parentcensusqualifiesallcomplete7!/8!classsets. Firstwitnessmembershipandfull-keytruthsqualifydecisionselection.'))
 clock('stage2_first_controls_complete',membership=len(rows),full=len(full))
if __name__=='__main__':qualify()
