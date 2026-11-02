"""Exchangeable genealogy construction; serial binding into the copied 892 code."""
import collections, functools, itertools, math, random
import copied893 as r
SUPPLIED=[list(x) for x in r.TREE]
GRIDS={'GL_COPY':[6,12,24],'GL_SPLIT':[4,8,16]}
def setting(law,mu):return f'{law}_mu{mu:02d}'
def geom(rng,mu,positive=False):
 p=1/mu if positive else 1/(mu+1)
 return int(math.log1p(-rng.random())/math.log1p(-p))+int(positive)
def structure(tree):
 forks={(a,b):d for a,b,d in tree};children={};depth={}
 def rec(node):
  if len(node)==1:return
  d=min(forks[tuple(sorted((a,b)))] for a,b in itertools.combinations(node,2));depth[node]=d
  groups=[]
  for b in node:
   for g in groups:
    if forks[tuple(sorted((b,g[0]))) ]>d:g.append(b);break
   else:groups.append([b])
  children[node]=[tuple(g) for g in groups]
  assert len(groups)>1
  for g in children[node]:rec(g)
 rec(tuple(range(9)))
 for a,b,d in tree:
  assert 0<=d<min(r.LENGTHS[a],r.LENGTHS[b])-1
 return children,depth
def frontier(tree,threshold=4):
 children,_=structure(tree);out=[]
 def visit(node):
  if len(node)<=threshold:out.append(node)
  else:
   for c in children[node]:visit(c)
 visit(tuple(range(9)))
 return out
def bind(tree,threshold=4):
 r.TREE=[tuple(x) for x in tree];r.FORK={(a,b):d for a,b,d in tree}
 r.PREFIX=[max(d for a,b,d in tree if i in (a,b)) for i in range(9)]
 r.CHILDREN,r.DEPTH=structure(tree)
 r.FRONTIER=[set(g) for g in frontier(tree,threshold) if len(g)>1]
def tree_for(law,mu,index,namespace):
 if law=='SUPPLIED':return SUPPLIED
 rng=random.Random(r.seed(893,namespace,'TREE',law,mu,index))
 if law=='GL_COPY':
  order=rng.sample(range(9),9);forks={}
  for j,b in enumerate(order[1:],1):
   a=rng.choice(order[:j]);d=min(geom(rng,mu),min(r.LENGTHS[a],r.LENGTHS[b])-2)
   for c in order[:j]:forks[tuple(sorted((b,c)))]=d if c==a else min(d,forks[tuple(sorted((a,c)))])
  return [[a,b,forks[a,b]] for a,b in itertools.combinations(range(9),2)]
 if law=='GL_SPLIT':
  root={};leaves=[root]
  for _ in range(8):
   node=leaves.pop(rng.randrange(len(leaves)));node['kids']=[{},{}];leaves.extend(node['kids'])
  labels=rng.sample(range(9),9)
  for node,label in zip(leaves,labels):node['label']=label
  def annotate(node):
   if 'kids' not in node:node['leaves']=[node['label']];node['height']=-1
   else:
    for child in node['kids']:annotate(child)
    node['leaves']=sorted(sum((c['leaves'] for c in node['kids']),[]));node['height']=1+max(c['height'] for c in node['kids'])
  annotate(root);forks={}
  def rec(node,parent=None):
   if 'kids' not in node:return
   raw=geom(rng,mu) if parent is None else parent+geom(rng,mu,True)
   d=min(raw,min(r.LENGTHS[b] for b in node['leaves'])-2-node['height'])
   for a in node['kids'][0]['leaves']:
    for b in node['kids'][1]['leaves']:forks[tuple(sorted((a,b)))]=d
   for c in node['kids']:rec(c,d)
  rec(root)
  return [[a,b,forks[a,b]] for a,b in itertools.combinations(range(9),2)]
 if law=='GL_HEADER':
  K,mu=mu;groups=collections.defaultdict(list)
  for b in range(9):groups[rng.randrange(K)].append(b)
  root=min(geom(rng,mu),min(r.LENGTHS)-3);forks={(a,b):root for a,b in itertools.combinations(range(9),2)}
  for group in groups.values():
   d=min(root+geom(rng,mu,True),min(r.LENGTHS[b] for b in group)-2)
   for a,b in itertools.combinations(group,2):forks[a,b]=d
  return [[a,b,forks[a,b]] for a,b in itertools.combinations(range(9),2)]
 raise ValueError(law)
def shape(tree,threshold=4):return ','.join(map(str,sorted(map(len,frontier(tree,threshold)))))
def signature(tree):
 children,depth=structure(tree)
 def rec(node):return ('L',) if len(node)==1 else (depth[node],tuple(sorted((rec(c) for c in children[node]),key=repr)))
 return rec(tuple(range(9)))
CARD_SIGNATURE=signature(SUPPLIED)
def card(tree):return signature(tree)==CARD_SIGNATURE
def exact(texts,tree):return all(r.lcp(texts[a],texts[b])==d for a,b,d in tree)
def generate(source,law,mu,index,namespace,books,threshold=4,tree=None):
 tree=tree if tree is not None else tree_for(law,mu,index,namespace)
 bind(tree,threshold)
 p=r.generate(source,index,namespace,books,forced_seed=r.seed(893,namespace,'TEXT',source,law,mu,index))
 p.update(tree=tree,genealogy=law,setting=setting(law,mu) if not isinstance(mu,tuple) else f'{law}_{mu[0]}_{mu[1]}',frontier=[list(x) for x in frontier(tree,threshold)],threshold=threshold)
 assert exact(p['texts'],tree)
 return p
def null(parent,namespace):
 bind(parent['tree'],parent['threshold'])
 n=r.null(parent,namespace,forced_seed=r.seed(893,namespace,'NULL',parent['setting'],parent['law'],parent['index']))
 n.update(tree=parent['tree'],genealogy=parent['genealogy'],setting=parent['setting'],frontier=parent['frontier'],threshold=parent['threshold'])
 return n
@functools.lru_cache(maxsize=131072)
def witness_caps(groups):
 # A constructive disjoint-run subclass. Each body's private delimiter makes
 # different runs maximal. Only one or two active groups can meet the bands:
 # three groups under <=7 bodies have sizes at most 3,2,2 and cannot attain
 # M>=12 with <=122 independent class columns (five length-24 runs).
 choices=[(gi,k,sorted(caps,reverse=True)[k-1]) for gi,caps in enumerate(groups) for k in range(2,len(caps)+1)]
 if any(k==3 and cap>=113 for _,k,cap in choices):return True
 for i,(gi,k,cap) in enumerate(choices):
  for gj,l,other in choices[i+1:]:
   if gi==gj or k+l>7:continue
   for ra in range(1,5):
    for rb in range(1,6-ra):
     if ra*k*(k-1)//2+rb*l*(l-1)//2<12:continue
     for x in range(24*ra,min(cap-ra,122-24*rb)+1):
      low=max(24*rb,100-x,math.ceil((327-k*x)/l))
      high=min(other-rb,122-x,(399-k*x)//l)
      if low<=high:return True
 return False

def reach(tree):
 caps=[tuple(sorted((r.LENGTHS[b]-max(d for a,c,d in tree if b in (a,c)) for b in group),reverse=True)) for group in frontier(tree) if len(group)>1]
 cert=witness_caps(tuple(sorted(caps)))
 # Necessary optimistic relaxation allows arbitrary classes/repeated positions,
 # but respects total capacity of at most seven usable bodies. The earliest
 # admissible cut is the frontier node depth, not each leaf max-prefix: a
 # cross-child window may use positions inside a deeper leaf opening.
 _,depth=structure(tree)
 usable=sorted((r.LENGTHS[b]-depth[group] for group in frontier(tree) if len(group)>1 for b in group),reverse=True)
 upper=sum(usable[:7])>=327
 return cert,upper
def final_label(tables,controls=True,control_only=False):
 if not controls:return 'FAILED_CONTROL'
 if control_only:return 'CONTROL_PASS'
 if any(v['MAPW']>4 for k,v in tables.items() if k.endswith('_NULL')):return 'NULLS_RISE'
 rates={source:[v['MAPW']/v['n'] for k,v in tables.items() if not k.endswith('_NULL') and k.endswith(':'+source)] for source in ['C1','G3L']}
 survives={s:any(x>=.082 for x in rr) for s,rr in rates.items()};needs={s:all(x<=.041 for x in rr) for s,rr in rates.items()}
 if all(survives.values()):return 'MAP_SURVIVES'
 if all(needs.values()):return 'MAP_NEEDS_FRAME'
 if any(survives[s] and needs[t] for s,t in [('C1','G3L'),('G3L','C1')]):return 'MAP_SPLIT'
 return 'MAP_PARTIAL'
