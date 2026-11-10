"""Exact inverse-transition graph folding for the reset card puzzle.

Known-text observations are word equations on the83card origins. A letter
action is a bijection, so equal sources with the same letter force equal
targets, and equal targets force equal sources. The known zero-letter action
is the full cyclic shift; modular offsets expose further forced equalities.
Numeric edges feed sound sparse-action completion back into the same graph.
No guessed state color, action, plaintext, or ciphertext repair is accepted.
"""
import itertools,collections
class Contradiction(Exception):pass
class Graph:
 def __init__(self,n,check=lambda:None):
  self.n=n;self.check=check;self.p=[];self.sz=[];self.value=[];self.glyph=[];self.out=[];self.inc=[];self.merges=0;self.edges=0
  for i in range(n):self.node(value=i)
 def node(self,value=-1,glyph=-1):
  i=len(self.p);self.p.append(i);self.sz.append(1);self.value.append(value);self.glyph.append(glyph);self.out.append({});self.inc.append({});return i
 def find(self,x):
  while self.p[x]!=x:self.p[x]=self.p[self.p[x]];x=self.p[x]
  return x
 def merge(self,x,y):
  todo=[(x,y)]
  while todo:
   a,b=map(self.find,todo.pop())
   if a==b:continue
   if self.value[a]>=0 and self.value[b]>=0 and self.value[a]!=self.value[b]:raise Contradiction('DISTINCT_CARD_ORIGINS')
   if self.glyph[a]>=0 and self.glyph[b]>=0 and self.glyph[a]!=self.glyph[b]:raise Contradiction('DISTINCT_GLYPH_NAMES')
   if self.sz[a]<self.sz[b]:a,b=b,a
   self.p[b]=a;self.sz[a]+=self.sz[b];self.value[a]=max(self.value[a],self.value[b]);self.glyph[a]=max(self.glyph[a],self.glyph[b]);self.merges+=1
   for table in (self.out,self.inc):
    for label,v in table[b].items():
     if label in table[a]:todo.append((table[a][label],v))
     else:table[a][label]=v
    table[b].clear()
   if self.merges%512==0:self.check()
 def add(self,u,label,v):
  u,v=self.find(u),self.find(v)
  if label in self.out[u]:self.merge(self.out[u][label],v)
  u,v=self.find(u),self.find(v)
  if label in self.inc[v]:self.merge(self.inc[v][label],u)
  u,v=self.find(u),self.find(v);old=label in self.out[u];self.out[u][label]=v;self.inc[v][label]=u;self.edges+=not old
 def step(self,u,label):
  u=self.find(u)
  if label in self.out[u]:return self.find(self.out[u][label])
  v=self.node();self.add(u,label,v);return self.find(v)
 def roots(self):return [i for i in range(len(self.p)) if self.find(i)==i]
 def triples(self):
  return [(r,a,self.find(v)) for r in self.roots() for a,v in self.out[r].items()]
class Offsets:
 def __init__(self,roots,n):self.p={x:x for x in roots};self.sz={x:1 for x in roots};self.d={x:0 for x in roots};self.n=n
 def find(self,x):
  if self.p[x]!=x:
   p=self.p[x];r,d=self.find(p);self.d[x]=(self.d[x]+d)%self.n;self.p[x]=r
  return self.p[x],self.d[x]
 def join(self,x,y,delta):
  a,da=self.find(x);b,db=self.find(y);w=(delta+da-db)%self.n
  if a==b:
   if w:raise Contradiction('ZERO_ACTION_CYCLIC_OFFSET')
   return
  if self.sz[a]<self.sz[b]:self.p[a]=b;self.d[a]=(-w)%self.n;self.sz[b]+=self.sz[a]
  else:self.p[b]=a;self.d[b]=w;self.sz[a]+=self.sz[b]
def local_legal(p,letter,readers):
 n=len(p)
 if sorted(p)!=list(range(n)):return False
 if letter==0 and p!=list(range(n)):return False
 unseen=set(range(n));cycles=0
 while unseen:
  u=next(iter(unseen));cycles+=1
  while u in unseen:unseen.remove(u);u=p[u]
 d=n-cycles
 return d<=2 and d%2==0 and all((p[r]+1)%n!=readers[letter] for r in readers)
def complete_facts(n,letter,readers,facts,check=lambda:None):
 """Entailed rows, exact whenever a nonidentity edge is known.

One moved edge mandates both endpoints. Three mandated sites force a3cycle;
four force two swaps. With two sites, enumerate every possible third site
or disjoint second pair. No list over the full83-card action ball is built.
 """
 if len(set(facts.values()))!=len(facts):raise Contradiction('ACTION_MATCHING')
 mandatory={i for i,v in facts.items() if i!=v}|{v for i,v in facts.items() if i!=v};fixed={i for i,v in facts.items() if i==v};free=sorted(set(range(n))-fixed)
 if mandatory&fixed or len(mandatory)>4:raise Contradiction('ACTION_SUPPORT')
 if letter==0:
  if any(i!=v for i,v in facts.items()):raise Contradiction('ZERO_ACTION_IDENTITY')
  return dict(enumerated=True,candidates=1,forced=dict(enumerate(range(n))))
 candidates=[]
 def accept(p):
  if local_legal(p,letter,readers) and all(p[i]==v for i,v in facts.items()):candidates.append(p)
 if not mandatory:
  if len(free)>6:return dict(enumerated=False,candidates=None,forced=dict(facts))
  for values in itertools.permutations(free):
   p=list(range(n))
   for i,v in zip(free,values):p[i]=v
   accept(p)
 elif len(mandatory)==2:
  a,b=sorted(mandatory);other=[v for v in free if v not in mandatory]
  for c in other:
   for seq in ((a,b,c),(a,c,b)):
    p=list(range(n))
    for i,v in zip(seq,seq[1:]+seq[:1]):p[i]=v
    accept(p)
  for ci,c in enumerate(other):
   if ci%16==0:check()
   for d in other[ci+1:]:
    p=list(range(n));p[a],p[b]=b,a;p[c],p[d]=d,c;accept(p)
 elif len(mandatory)==3:
  a,b,c=sorted(mandatory)
  for seq in ((a,b,c),(a,c,b)):
   p=list(range(n))
   for i,v in zip(seq,seq[1:]+seq[:1]):p[i]=v
   accept(p)
 else:
  a,b,c,d=sorted(mandatory)
  for pairs in (((a,b),(c,d)),((a,c),(b,d)),((a,d),(b,c))):
   p=list(range(n))
   for i,v in pairs:p[i],p[v]=v,i
   accept(p)
 if not candidates:raise Contradiction('NO_LEGAL_SPARSE_ACTION_COMPLETION')
 forced={i:candidates[0][i] for i in range(n) if all(p[i]==candidates[0][i] for p in candidates[1:])}
 return dict(enumerated=True,candidates=len(candidates),forced=forced)
def cyclic_fold(g):
 while True:
  g.check();roots=g.roots();uf=Offsets(roots,g.n)
  for u,a,v in g.triples():
   if a==0:uf.join(u,v,1)
  anchors={}
  for r in roots:
   c,d=uf.find(r)
   if g.value[r]>=0:
    val=(g.value[r]-d)%g.n
    if c in anchors and anchors[c]!=val:raise Contradiction('CYCLIC_CARD_ANCHORS')
    anchors[c]=val
  representatives={};before=g.merges
  for r in roots:
   c,d=uf.find(r)
   if c in anchors:g.merge(r,(anchors[c]+d)%g.n)
   elif (c,d) in representatives:g.merge(r,representatives[c,d])
   else:representatives[c,d]=r
  if g.merges==before:return uf
def build(n,a,readers,ct,cells,known,fixed_T,fixed_q,check=lambda:None):
 g=Graph(n,check);qnodes=[g.node(glyph=y) for y in range(n)]
 if fixed_q is not None:
  for y,v in enumerate(fixed_q):g.merge(qnodes[y],v)
 for letter,p in fixed_T.items():
  for i,v in enumerate(p):g.add(i,letter,(v+1)%n)
 observations=[];longest=max(map(len,ct),default=0)
 for t in range(longest):
  check()
  for b,row in enumerate(ct):
   if t>=len(row) or any(cells[b][u] not in known for u in range(t+1)):continue
   state=readers[known[cells[b][t]]]
   for u in range(t-1,-1,-1):state=g.step(state,known[cells[b][u]])
   g.merge(state,qnodes[row[t]]);observations.append((b,t))
 rounds=0;added_total=0;last_candidates={}
 while True:
  check();rounds+=1;uf=cyclic_fold(g);facts=[{} for _ in range(a)]
  for u,label,v in g.triples():
   if g.value[u]>=0 and g.value[v]>=0:
    p=g.value[u];image=(g.value[v]-1)%n
    if p in facts[label] and facts[label][p]!=image:raise Contradiction('FUNCTIONAL_ACTION_FACT')
    facts[label][p]=image
  added=0
  for label,ff in enumerate(facts):
   check();r=complete_facts(n,label,readers,ff,check);last_candidates[label]=r['candidates']
   for p,v in r['forced'].items():
    u=g.find(p);to=g.find((v+1)%n)
    if label not in g.out[u] or g.find(g.out[u][label])!=to:g.add(u,label,to);added+=1
  added_total+=added
  if not added:break
 uf=cyclic_fold(g);roots=g.roots();groups=collections.defaultdict(list)
 for r in roots:
  c,d=uf.find(r);groups[c].append((r,d))
 stats=dict(initial_graph_nodes=len(g.p),residual_graph_nodes=len(roots),state_merges=g.merges,cyclic_color_components=len(groups),feedback_rounds=rounds,entailed_numeric_edges_added=added_total,known_word_observations=len(observations),numeric_action_rows=[len(f) for f in facts],candidate_action_counts=last_candidates,residual_edges=sum(len(g.out[r]) for r in roots))
 return g,uf,groups,observations,stats
