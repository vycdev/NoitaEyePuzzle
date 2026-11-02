"""Map-free literal grammar/room generators. Imports only public books/framing."""
from common878 import *
import re
BOOKS=None;WORDS={}
SETTINGS={law:[dict(id=f'{law}_{n}_{w}_{v}',law=law,count=n,words=w,variant=v) for n in (2,3) for w in (4,5,6) for v in (0,1)] for law in ('C1','G3L')}
def book_for(index):
 global BOOKS
 if BOOKS is None:BOOKS=read(BOOKPATH)
 lang='en' if index%2==0 else 'fi';bs=[b for b in BOOKS if b['language']==lang]
 return bs[(index//2)%len(bs)]
def lex(b):
 if b['book'] not in WORDS:WORDS[b['book']]=[m.group() for m in re.finditer(r'[^ ]+ *',b['text'])]
 return WORDS[b['book']]
def pattern(text):
 d={};return tuple(d.setdefault(c,len(d)) for c in text)
def prefix(rng,A):
 out=[[] for _ in L]
 for t in range(max(OPEN)+1):
  active=[b for b in range(9) if t<=OPEN[b]];u=UF(9)
  for i,j,f in TREE:
   if t<f and i in active and j in active:u.union(i,j)
  groups=collections.defaultdict(list)
  for b in active:groups[u.root(b)].append(b)
  colors=rng.sample(range(A),len(groups))
  for group,c in zip(groups.values(),colors):
   for b in group:out[b].append(c)
 return out
def bad24(pt):
 return any(pt[i][t:t+24]==pt[j][t:t+24] for i,j,f in TREE for t in range(f+1,min(L[i],L[j])-23))
def generate(spec,trial,index,prefix_override=None):
 revision=spec if spec["law"] in ("RW","RD") else None
 if revision:
  frame=spec["frame"];base=__import__("common878").read(D/"FRAMES.json")[frame]
  spec=dict(next(x for x in SETTINGS[frame] if x["id"]==base),revision=revision)
 b=book_for(index);W=lex(b);rng=random.Random(seed('source',revision['id'] if revision else spec['id'],trial));A=len(b['alphabet']);lookup={c:i for i,c in enumerate(b['alphabet'])}
 def run(n):
  p=rng.randrange(len(W)-n+1);history=[]
  for _ in range(n):
   if revision and revision['law']=='RW' and history and rng.random()<revision['p']:
    word=rng.choice(history[-revision['w']:])
   else:word=W[p];p=(p+1)%len(W)
   history.append(word)
  if revision and revision['law']=='RD' and len(history)>=revision['k'] and rng.random()<revision['p']:
   tail=history[-revision['k']:];where=rng.randrange(len(tail));choices=[x for x in history if x!=tail[where]]
   if choices:tail[where]=rng.choice(choices);history.extend(tail)
  return ''.join(history)
 def terminal(n):return [lookup[c] for c in run(n)]
 pre=prefix(rng,A) if prefix_override is None else prefix_override;streams=[[]for _ in L];placements=[];nodes=[];collisions=0
 def add(body,text,obj=None,node_ref=None):
  if len(streams[body])+len(text)>L[body]-len(pre[body]):return False
  start=len(pre[body])+len(streams[body]);streams[body].extend(text)
  if obj is not None:placements.append(dict(body=body,start=start,text=text,obj=obj,node_ref=node_ref))
  return True
 if spec['law']=='PROSE':
  for body in range(9):
   while len(streams[body])<L[body]-len(pre[body]):streams[body].extend(terminal(24))
 else:
  for gi,group in enumerate(GROUPS):
   n,w=spec['count'],spec['words'];pool=[];intern={}
   if spec['law']=='C1':
    # Definition order is a permutation independent of topological order.
    # A parent references its leaf, so sibling references point both directions.
    labels=rng.sample(range(2*n),2*n)
    for m in range(n):
     leaf=terminal(w);head=terminal(1) if spec['variant'] else []
     nodes.extend([dict(id=f'{gi}:{labels[2*m]}',rhs=[dict(terminal=leaf)]),dict(id=f'{gi}:{labels[2*m+1]}',rhs=[dict(terminal=head),dict(ref=f'{gi}:{labels[2*m]}')])])
     pool.append((f'{gi}:{m}',leaf,head+leaf))
    for rank,body in enumerate(rng.sample(list(group),len(group))):
     order=rng.sample(range(n),n)
     for m in order:
      add(body,terminal(1+rng.randrange(3)))
      obj,leaf,parent=pool[m];is_parent=bool(spec['variant'] and rng.randrange(2));text=parent if is_parent else leaf
      add(body,text,obj,f'{gi}:{labels[2*m+int(is_parent)]}')
   elif spec['law']=='G3L':
    def room(text):
     nonlocal collisions
     pat=pattern(text)
     if pat in intern:
      obj,old=intern[pat];collisions+=old!=text;return obj,old
     obj=f'{gi}:{len(intern)}';intern[pat]=(obj,text);return obj,text
    pool=[room(terminal(w)) for _ in range(n)]
    for body in rng.sample(list(group),len(group)):
     used=set()
     for slot in range(2):
      add(body,terminal(1+rng.randrange(3)));choices=[p for p in pool if p[0]not in used]
      obj,text=rng.choice(choices) if choices and (spec['variant'] or rng.randrange(2)) else room(terminal(w))
      used.add(obj);add(body,text,obj)
   else:raise ValueError(spec)
  for body in range(9):
   while len(streams[body])<L[body]-len(pre[body]):streams[body].extend(terminal(12))
 pt=[p+s[:n-len(p)] for p,s,n in zip(pre,streams,L)]
 # Retain exact private letters separately for a placement-only structural null.
 private=[]
 for body in range(9):
  mask=set(t for p in placements if p['body']==body for t in range(p['start'],p['start']+len(p['text'])))
  private.extend(pt[body][t] for t in range(len(pre[body]),L[body]) if t not in mask)
 for i,j,f in TREE:assert pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f]
 if spec['law']=='C1':
  for body in range(9):
   rhs=[];cursor=0
   for p in sorted([p for p in placements if p['body']==body],key=lambda p:p['start']):
    rhs.extend([dict(terminal=pt[body][cursor:p['start']]),dict(ref=p['node_ref'])]);cursor=p['start']+len(p['text'])
   rhs.append(dict(terminal=pt[body][cursor:]));nodes.append(dict(id=f'body:{body}',rhs=rhs))
 # Serialized definition order is identifier order, independent of DAG rank.
 nodes=sorted(nodes,key=lambda node:node['id'])
 return dict(revision=revision,pt=pt,A=A,book=b['book'],language=b['language'],law=spec['law'],setting=spec['id'],trial=trial,index=index,placements=placements,private=private,nodes=nodes,intern_collisions=collisions,rejected=bad24(pt),generator_inputs=['public book','body lengths','opening tree','declared setting','seed'])
def structural_null(s,trial):
 rng=random.Random(seed('structural-null-whole-phrases-v2',trial,s['setting']));caps=[n-o-1 for n,o in zip(L,OPEN)];atoms=[];space=s['A']-1
 def private_atoms(text):
  start=0
  for i,c in enumerate(text):
   if c==space:atoms.append(dict(text=text[start:i+1],obj=None));start=i+1
  if start<len(text):atoms.append(dict(text=text[start:],obj=None))
 for body in range(9):
  cursor=OPEN[body]+1
  for p in sorted([p for p in s['placements']if p['body']==body],key=lambda p:p['start']):
   private_atoms(s['pt'][body][cursor:p['start']]);atoms.append(dict(text=p['text'],obj=p['obj']));cursor=p['start']+len(p['text'])
  private_atoms(s['pt'][body][cursor:])
 assert sum(len(p['text'])for p in atoms)==sum(caps)
 # Random subset-sum packing of indivisible phrase/word atoms. Bitset dynamic
 # programming is a packer, never a repeat-map selector. Failed packing attempts
 # redraw only a permutation, without measuring locality or MAPX.
 attempts=0
 while True:
  attempts+=1;left=atoms[:];rng.shuffle(left);placed=[[]for _ in L];ok=True
  for body in sorted(range(9),key=lambda b:-caps[b]):
   rng.shuffle(left);target=caps[body];bits=1;history=[];mask=(1<<(target+1))-1
   for p in left:
    history.append(bits);bits|=bits<<len(p['text']);bits&=mask
    if bits>>target&1:break
   if not(bits>>target&1):ok=False;break
   chosen=set();remain=target
   for j in range(len(history)-1,-1,-1):
    if history[j]>>remain&1:continue
    chosen.add(j);remain-=len(left[j]['text'])
   assert remain==0
   placed[body]=[p for j,p in enumerate(left)if j in chosen];left=[p for j,p in enumerate(left)if j not in chosen]
  if ok:assert not left;break
  assert (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()<12600,'null packing awake limit'
 pt=[];manifest=[]
 for body in range(9):
  rng.shuffle(placed[body]);out=s['pt'][body][:OPEN[body]+1]
  for p in placed[body]:
   manifest.append(dict(body=body,start=len(out),text=p['text'],obj=p['obj']));out+=p['text']
  assert len(out)==L[body];pt.append(out)
 wanted=collections.Counter((p['obj'],tuple(p['text']))for p in atoms);actual=collections.Counter((p['obj'],tuple(p['text']))for p in manifest);assert wanted==actual
 return dict(pt=pt,placements=[p for p in manifest if p['obj']is not None],all_atoms=manifest,atom_multiset_hash=digest(sorted((str(a),list(b),n)for(a,b),n in wanted.items())),law=s['law'],setting=s['setting'],parent_hash=digest(s['pt']),attempts=attempts)
