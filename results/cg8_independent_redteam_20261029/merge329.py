#!/usr/bin/env python3
"""Post-seal diagnostic: independent last-state merge multiplicities."""
from collections import defaultdict
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import runner329 as R
R.clock('post-seal toy state diagnostic start')
def kernel(n,a,pattern):
 s=list(range(n))
 for x in range(a):s[x],s[x+a]=s[x+a],s[x]
 actions=[]
 for x in range(a):
  u=s.copy()
  if x%4==3:u[0],u[a]=u[a],u[0]
  actions.append(u)
 state={(tuple(range(n)),tuple(range(n))):1}
 for t,condition in enumerate(pattern):
  unequal=(24<=t<28 or 32<=t<36) if len(pattern)==49 else t<4
  choices=[(x,y) for x in range(a) for y in range(a) if (x!=y)==unequal];nxt=defaultdict(int)
  for (p,q),count in state.items():
   for x,y in choices:
    if condition is not None and (p[x]==q[y])!=condition:continue
    nxt[(tuple(p[i] for i in actions[x]),tuple(q[i] for i in actions[y]))]+=count
  state=nxt
 return sum(v for (p,q),v in state.items() if p==q)
old=next(x for x in json.loads((R.ROOT/'results/marathon20_mergeable_decks_20261029/TOY_PROBABILITIES.json').read_text()) if x['id']=='CG8');out=[]
for c in old['cells']:
 n,a=c['N'],c['A'];mask=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13;run=[None]*4+[True]*13;v=[kernel(n,a,mask),kernel(n,a,run)];o=[int(c['mask']['complete_state_merge_numerator']),int(c['run13']['complete_state_merge_numerator'])];assert v==o;out.append({'N':n,'A':a,'mask_complete_state_merge_numerator':str(v[0]),'run_complete_state_merge_numerator':str(v[1]),'matches':True})
R.write(R.P/'MERGE_DIAGNOSTIC.json',out);R.clock('post-seal toy state diagnostic checkpoint');print(json.dumps(out))
