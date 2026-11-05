"""Additional supplied-key controls with the actual opening-tree geometry."""
from cd1089_solver import *
from cd1089_source import base_source
from cd1089_controls import literal_encode
from cd1089_sources import SHAPES,ADMITTED,crib_of

def main():
 clock('stage1_tree_controls_before');rows=[];faults=[]
 for i,name in enumerate(ADMITTED):
  seed=1089003000+i;m=recipe(name);(pt,_),copies=base_source(seed,None);sigma=list(range(83));random.Random(seed+3000).shuffle(sigma);h=classes(m,seed);ct=literal_encode(m,pt,sigma,h);crib=crib_of(pt,SHAPES[0])
  assert all(lcp(pt[a],pt[b])==k for a,b,k in TREE)
  o,c=solve(m,ct,f'tree_full_{name}',cap=30,supplied=sigma,given_classmap=h,crib=crib)
  assert o['status']=='SAT'and o['witnesses'][0]['text']==pt
  rows.append(dict(recipe=name,call=c,correct=1027,all36forks=True))
  if i<4:
   bad=copy.deepcopy(crib)
   for row in bad:row[0]=(row[0]+1)%27
   assert all(bad[a][:min(k,len(bad[a]),len(bad[b]))]==bad[b][:min(k,len(bad[a]),len(bad[b]))]for a,b,k in TREE)
   o,c=solve(m,ct,f'tree_wrong_forced_{name}',cap=30,supplied=sigma,given_classmap=h,crib=bad)
   assert o['status']=='COMPLETE'and not o['witnesses']
   faults.append(dict(recipe=name,tree_consistent=True,forced_first_letter_changed_in_all9bodies=True,empty=True,call=c))
 write(R/'CONTROLS_TREE1089.json',dict(status='PASS',full=rows,sensitive_faults=faults,reason='Check supplied-key positives and four faults with the real opening tree, supplementing the separate random-reset controls without overwriting them.'))
 clock('stage1_tree_controls_complete',full=len(rows),faults=len(faults))
if __name__=='__main__':main()
