import itertools, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from toy329 import key,step,dp,brute,check_guard

def inverse_step(pos,acts,x):
 c=pos.index(x)
 inv=[0]*len(pos)
 for i,j in enumerate(acts[x]): inv[j]=i
 return c,tuple(inv[p] for p in pos)

def run():
 for n,a in [(6,2),(7,3),(9,4)]:
  acts=key(n,a)
  assert check_guard(n,a)
  for word in itertools.product(range(a),repeat=5):
   d=tuple(range(n)); p=tuple(range(n))
   for x in word:
    c,d=step(d,acts,x); z,p=inverse_step(p,acts,x)
    assert c==z and all(d[p[v]]==v for v in range(n))
  assert acts[0] == acts[1]
  if a==4: assert acts[3] != acts[0]
 # Deck discrepancy cancels on two active/non-active mismatches.
 acts=key(9,4); d=e=tuple(range(9)); supports=[]
 for x,y in [(0,3),(0,3),(1,1)]:
  _,d=step(d,acts,x); _,e=step(e,acts,y); supports.append(sum(u!=v for u,v in zip(d,e)))
 assert supports==[2,0,0]
 pat=[True,True,False,True,False,True,True,True]; forced=[not x for x in pat]
 b=brute(6,2,pat,forced); v=dp(6,2,pat,forced)
 assert b==(int(v['numerator']),int(v['denominator']))==(256,256)
 print(json.dumps({'inverse_representation_words':sum(a**5 for a in [2,3,4]),'guard_universal_by_action':True,'scaled_binary_paths':256,'cancellation_support':supports}))
if __name__=='__main__':run()
