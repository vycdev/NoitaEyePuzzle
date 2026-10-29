import json,collections,pathlib
from fields import selected
from study import ROOT,OLD
from support_tight import run

def tree(x):
 return [[next((k for k,(a,b) in enumerate(zip(x[i],x[j])) if a!=b),min(len(x[i]),len(x[j]))) for j in range(9)] for i in range(9)]
out=[]
for A,base in [(6,212000000),(4,212002000)]:
 for i in range(4):
  _,a=selected(OLD/f'case_{base+100+i}.json',{'truth'});_,b=selected(OLD/f'case_{base+200+i}.json',{'truth'});x=a['truth'];y=b['truth']; t=tree(x)
  hist=all(collections.Counter(v)==collections.Counter(w) for v,w in zip(x,y)); opens=[max(t[i][j] for j in range(9) if j!=i) for i in range(9)]; opening=all(u[:n+1]==v[:n+1] for u,v,n in zip(x,y,opens)); tree_same=t==tree(y)
  assert hist and opening and tree_same
  out.append({'A':A,'index':i,'unigrams':hist,'opening_prefix':opening,'opening_tree':tree_same})
(ROOT/'CASE_VALIDATION.json').write_text(json.dumps({'pairs':out,'verdict':'PASS','book_coordinate_reconstruction':'not attempted'},indent=2)+'\n')
print('paired null histogram and opening checks',len(out),'PASS')
