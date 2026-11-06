"""Short exposed leaf-census measurement before budget selection."""
from op1099_leaf import *
def prepare():
 clock('stage1_prepare_before');f=read(ROOT/'results/cribdeck_1089_20261106/REFUTATION_FREEZE1089.json');rows=[]
 for c in [c for c in f['cases']if c['recipe']=='PORT10']:
  for k in ['plant','null']:
   p=ROOT/c[k]['path'];assert sha(p)==c[k]['sha256'];x=read(p)
   dest=G/f'inputs/pilot{c["i"]}_{k}.json';write(dest,dict(recipe=x.get('recipe',recipe('PORT10')),ciphertext=x['ciphertext']))
   if k=='plant':write(G/f'answers/pilot{c["i"]}.json',x)
   rows.append(dict(case=c['i'],kind=k,input=pin(dest),source=c[k]))
 write(R/'PILOT_INPUT_SEAL1099.json',dict(before_calls=True,cases=rows));clock('stage1_prepare_complete')

def measure():
 clock('stage1_measure_before');rows=[]
 # Exposed true leaf at5,15,30 sec and two wrong leaves at5sec. No pilot outcomes influence this menu.
 for i in range(2):
  a=read(G/f'answers/pilot{i}.json');pair=a['plaintext'][0][:2]
  for seconds in [5,15,30]:
   q=leaf(a['recipe'],a['ciphertext'],pair,f'measure_true{i}_{seconds}',seconds,256);rows.append(dict(case=i,kind='plant',true=True,**q))
  for kind in ['plant','null']:
   x=read(G/f'inputs/pilot{i}_{kind}.json');wrong=[(pair[0]+1)%27,pair[1]]
   q=leaf(x['recipe'],x['ciphertext'],wrong,f'measure_wrong{i}_{kind}',5,256);rows.append(dict(case=i,kind=kind,true=False,**q))
 write(R/'EXPOSED_MEASUREMENT1099.json',dict(before_budget_freeze=True,rows=rows));clock('stage1_measure_complete')
if __name__=='__main__':globals()[sys.argv[1]]()
