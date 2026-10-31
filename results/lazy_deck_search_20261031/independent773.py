"""Independent reference: move card positions, never gather deck arrays."""
import itertools

def replay(key,text):
 n=key['n'];inverse=[]
 for action in key['actions']:
  v=[0]*n
  for x,y in enumerate(action):v[y]=x
  inverse.append(v)
 pos=[0]*n
 for site,label in enumerate(key['deck']):pos[label]=site
 out=[]
 for body in text:
  p=pos.copy();r=[]
  for letter in body:
   r.append(p.index(key['read'][letter]));p=[inverse[letter][site] for site in p]
  out.append(r)
 return out

def lazy(pk,k,cap=20000,reset_binding=False,noninjective=False,dead_depth=False):
 n=k['n'];a=k['a'];sequence=[(b,t,label) for b,row in enumerate(pk['ciphertext']) for t,label in enumerate(row)];L=len(sequence)
 inv=[]
 for action in k['actions']:
  u=[0]*n
  for x,y in enumerate(action):u[y]=x
  inv.append(u)
 nodes=0;best=0;capped=False
 def dfs(d,positions,binding,used):
  nonlocal nodes,best,capped
  if nodes>=cap:capped=True;return
  nodes+=1;best=max(best,d)
  if d==L:return
  b,t,label=sequence[d]
  if t==0:
   positions=list(range(n))
   if reset_binding:binding={};used=set()
  if label in binding:
   candidates=[(j,binding[label]) for j,r in enumerate(k['read']) if positions[binding[label]]==r]
  else:
   candidates=[(j,positions.index(r)) for j,r in enumerate(k['read']) if noninjective or positions.index(r) not in used]
  if dead_depth and not candidates:best=max(best,d+1)
  for j,card in candidates:
   dfs(d+1,[inv[j][x] for x in positions],{**binding,label:card},used|{card})
   if best==L or capped:return
 dfs(0,list(range(n)),{},set())
 return dict(DL=best,nodes=nodes,capped=capped)

def brute_decks(pk,k):
 n=k['n'];L=sum(map(len,pk['ciphertext']));best=0
 for deck in itertools.permutations(range(n)):
  depth=0;alive=True
  for row in pk['ciphertext']:
   d=list(deck)
   for label in row:
    bank=[d[r] for r in k['read']]
    if label not in bank:alive=False;break
    j=bank.index(label);depth+=1;d=[d[x] for x in k['actions'][j]]
   if not alive:break
  best=max(best,depth)
  if best==L:break
 return best
