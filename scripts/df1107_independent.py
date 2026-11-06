"""Independent literal-card encrypter and necessary-domain puzzle checker.

Derived from the recipe prose, without importing the earlier deck implementations.
EMPTY is a certificate; OPEN is a necessary relaxation, never a key claim.
"""
from df1107_common import *

def recipe(name,n=83,A=27):
 b=2 if name=='BANK2' else 1 if name=='BANK1' else 0
 q=10 if name=='PORT10' else 7 if name=='PORT7' else 4
 return dict(n=n,A=A,bank=[(3*a+b)%n for a in range(A)],p=1%n,q=q%n,arm='U' if name=='H27' else 'P',name=name)
def member(m,s,k,arm,n=83,A=27):return dict(n=n,A=A,bank=[(m*a+s)%n for a in range(A)],p=0,q=k,arm=arm,m=m,s=s,k=k)
def physical_encrypt(model,texts,deck,action_map=None):
 n=model['n'];bank=model['bank'];p=model['p'];q=model['q'];out=[]
 h=action_map if action_map is not None else [a%2 for a in range(model['A'])]
 for text in texts:
  cards=list(deck);row=[]
  for a in text:
   row.append(cards[bank[a]])
   # Build the entire right-composed physical deck, not a swap-coordinate circuit.
   updated=[]
   for x in range(n):
    z=(x+1)%n
    if h[a]:z=q if z==p else p if z==q else z
    updated.append(cards[z])
   cards=updated
  out.append(row)
 return out

def physical_census(model,packet):
 """Every physical naming, independently decoded; P only, exact finite oracle."""
 assert model['arm']=='P'
 n=model['n'];inv={x:a for a,x in enumerate(model['bank'])};count=0;witnesses=[]
 for initial in itertools.permutations(range(n)):
  alltexts=[];ok=True
  for row in packet:
   cards=list(initial);text=[]
   for g in row:
    site=cards.index(g)
    if site not in inv:ok=False;break
    a=inv[site];text.append(a);updated=[]
    for x in range(n):
     z=(x+1)%n
     if a%2:z=model['q'] if z==model['p'] else model['p'] if z==model['q'] else z
     updated.append(cards[z])
    cards=updated
   if not ok:break
   alltexts.append(text)
  if ok:count+=1;witnesses.append((initial,alltexts))
 return count,witnesses

def matching(dom,n,prune=True):
 """Augmenting paths plus independently constructed alternating reachability."""
 owner=[-1]*n;choice=[-1]*n
 def augment(g,seen):
  bits=dom[g]
  while bits:
   one=bits&-bits;bits-=one;s=one.bit_length()-1
   if seen[s]:continue
   seen[s]=True
   if owner[s]<0 or augment(owner[s],seen):owner[s]=g;choice[g]=s;return True
  return False
 for g in sorted(range(n),key=lambda g:dom[g].bit_count()):
  if not augment(g,[False]*n):return None
 if not prune:return dom[:]
 reach=[]
 for g in range(n):
  bits=dom[g];r=1<<g
  while bits:
   one=bits&-bits;bits-=one;r|=1<<owner[one.bit_length()-1]
  reach.append(r)
 for k in range(n):
  bit=1<<k
  for g in range(n):
   if reach[g]&bit:reach[g]|=reach[k]
 out=[]
 for g in range(n):
  bits=dom[g];r=0
  while bits:
   one=bits&-bits;bits-=one
   if reach[owner[one.bit_length()-1]]&(1<<g):r|=one
  out.append(r)
 return out

class Domains:
 def __init__(self,model,packet,facts=None,naming=None):
  self.model=model;self.packet=packet;n=model['n'];A=model['A'];self.n=n
  self.v=[1<<x for x in range(n)];self.names=[(1<<n)-1 for _ in range(n)] if naming is None else [1<<naming.index(g) for g in range(n)]
  self.obs=[];self.gates=[];self.trie={};self.facts=facts
  # Trie prefixes are deterministic under injective banks and a fixed reset deck.
  root=dict(state=list(range(n)),children={})
  for b,row in enumerate(packet):
   node=root
   for t,g in enumerate(row):
    if g not in node['children']:
     refs=[node['state'][(x+t)%n] for x in model['bank']]
     i=len(self.obs);self.obs.append(dict(g=g,refs=refs,letters=(1<<A)-1,acts=3,positions=[]))
     state=node['state'][:];x=state[(model['p']+t)%n];y=state[(model['q']+t)%n]
     u=len(self.v);self.v.extend([self.v[x]|self.v[y]]*2)
     state[(model['p']+t)%n]=u;state[(model['q']+t)%n]=u+1
     self.gates.append((x,y,u,u+1,i));node['children'][g]=dict(state=state,children={},i=i)
    node=node['children'][g];i=node['i'];self.obs[i]['positions'].append((b,t));self.trie[b,t]=i
  if facts is not None:
   for o in self.obs:o['active']=any(p in facts for p in o['positions'])
  else:
   for o in self.obs:o['active']=True
  self.rounds=0;self.failure=None
 def solve(self,do_matching=True):
  n=self.n;model=self.model;A=model['A'];even=sum(1<<a for a in range(A)if a%2==0);odd=((1<<A)-1)^even
  while True:
   self.rounds+=1;changed=False
   def put(i,d):
    nonlocal changed
    d&=self.v[i]
    if d!=self.v[i]:self.v[i]=d;changed=True
    return bool(d)
   for x,y,u,v,i in self.gates:
    o=self.obs[i];acts=o['acts']
    if model['arm']=='P':acts&=(1 if o['letters']&even else 0)|(2 if o['letters']&odd else 0)
    allowed=(1 if acts&1 and self.v[x]&self.v[u] and self.v[y]&self.v[v] else 0)|(2 if acts&2 and self.v[y]&self.v[u] and self.v[x]&self.v[v] else 0)
    if not allowed:self.failure=['transition',i];return self.result('EMPTY')
    if allowed!=o['acts']:o['acts']=allowed;changed=True
    if model['arm']=='P':
     letters=o['letters']&((even if allowed&1 else 0)|(odd if allowed&2 else 0))
     if letters!=o['letters']:o['letters']=letters;changed=True
    vx,vy,vu,vv=self.v[x],self.v[y],self.v[u],self.v[v]
    vals=[(x,(vu if allowed&1 else 0)|(vv if allowed&2 else 0)),(y,(vv if allowed&1 else 0)|(vu if allowed&2 else 0)),(u,(vx if allowed&1 else 0)|(vy if allowed&2 else 0)),(v,(vy if allowed&1 else 0)|(vx if allowed&2 else 0))]
    for j,d in vals:
     if not put(j,d):self.failure=['origin',j];return self.result('EMPTY')
   for i,o in enumerate(self.obs):
    if not o['active']:continue
    g=o['g'];letters=o['letters'];keep=0;sites=0;refs=set()
    while letters:
     bit=letters&-letters;letters-=bit;a=bit.bit_length()-1;r=o['refs'][a];support=self.v[r]&self.names[g]
     if support:keep|=bit;sites|=support;refs.add(r)
    if not keep:self.failure=['observation',i,o['positions']];return self.result('EMPTY')
    if keep!=o['letters']:o['letters']=keep;changed=True
    if sites!=self.names[g]:self.names[g]=sites;changed=True
    if len(refs)==1:
     if not put(next(iter(refs)),sites):self.failure=['selected_origin',i];return self.result('EMPTY')
   if do_matching:
    z=matching(self.names,n)
    if z is None:self.failure=['Hall'];return self.result('EMPTY')
    if z!=self.names:self.names=z;changed=True
   if not changed:return self.result('OPEN')
 def result(self,status):return dict(status=status,rounds=self.rounds,failure=self.failure,naming_sizes=[x.bit_count()for x in self.names],source_sizes=[o['letters'].bit_count()for o in self.obs],naming_sum=sum(x.bit_count()for x in self.names),trie_nodes=len(self.obs))

def reachability(model,length):
 """Literal inverse-action card paths, independent of the swap-coordinate checker."""
 n=model['n'];U=[]
 for c in [0,1]:
  u=[]
  for x in range(n):
   z=(x+1)%n
   if c:z=model['q'] if z==model['p'] else model['p'] if z==model['q'] else z
   u.append(z)
  U.append(u)
 paths=[1<<s for s in range(n)];out=[]
 for t in range(length):
  out.append(0)
  for s in model['bank']:out[-1]|=paths[s]
  paths=[paths[U[0][s]]|paths[U[1][s]] for s in range(n)]
 return out

def tier_a(model,packet):
 possible=reachability(model,max(map(len,packet)));old={};acc={}
 for b,row in enumerate(packet):
  for t,g in enumerate(row):
   d=possible[t]
   for bb,tt,prior in old.get(g,[]):
    if not d&prior:return dict(status='EMPTY',kind='disjoint_pair',facts=[[bb,tt,g],[b,t,g]],counts=[prior.bit_count(),d.bit_count()],sets=[str(prior),str(d)])
   old.setdefault(g,[]).append((b,t,d));acc[g]=acc.get(g,(1<<model['n'])-1)&d
   if not acc[g]:return dict(status='EMPTY',kind='glyph_intersection',glyph=g,facts=[[bb,tt,g]for bb,tt,_ in old[g]])
 return dict(status='OPEN')
