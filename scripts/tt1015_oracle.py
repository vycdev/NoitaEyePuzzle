"""Separate per-tuple correction oracle, using shared spans and fork capacities.

No counter implementation is imported. All costs are the pinned positional
spelling law. The witness is a literal exact opening tree.
"""
import functools,itertools
ALPH={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
TREE=(2,[(24,[0,1,2]),(5,[3,(9,[4,(20,[6,7,8])]),5])])
SHAPE=[30,30,30,6,11,6,25,25,25]
def layout(A,orth=True):
 groups=['vw','ck']+(['aäå','oö'] if A==30 else []) if orth else []
 cls={c:next((g for g in groups if c in g),c) for c in ALPH[A]}
 members=tuple(dict.fromkeys(cls.values()));return cls,members

def leaves(t):return (t,) if isinstance(t,int) else sum((leaves(c) for c in t[1]),())

def solve(strings,A,e=1,orth=True,tree=TREE):
 cls,members=layout(A,orth);raw=[tuple(cls[c] for c in s) for s in strings]
 if any(len(s)<n for s,n in zip(strings,SHAPE)) and tree==TREE:return None
 @functools.lru_cache(None)
 def rec(t,start,budget):
  if isinstance(t,int):return ()
  depth,children=t;ls=leaves(t);states={budget:()}
  for p in range(start,depth):
   vals={raw[b][p] for b in ls};nxt={}
   for st,ed in states.items():
    for v in vals:
     ns=tuple(k-int(raw[b][p]!=v) for b,k in zip(ls,st))
     if min(ns)<0:continue
     nxt.setdefault(ns,ed+tuple((b,p,v[0]) for b in ls))
   states=nxt
   if not states:return None
  for st,ed in states.items():
   bybody=dict(zip(ls,st));options=[]
   for child in children:
    cs=leaves(child);opts=[]
    for v in members:
     ns=tuple(bybody[b]-int(raw[b][depth]!=v) for b in cs)
     if min(ns)<0:continue
     tail=rec(child,depth+1,ns)
     if tail is not None:opts.append((v,tail))
    options.append(opts)
   if any(not x for x in options):continue
   for choice in itertools.product(*options):
    counts={v:sum(z[0]==v for z in choice) for v,_ in choice}
    if any(n>len(v) for v,n in counts.items()):continue
    used={};out=list(ed)
    for child,(v,tail) in zip(children,choice):
     k=used.get(v,0);used[v]=k+1;letter=v[k]
     out.extend((b,depth,letter) for b in leaves(child));out.extend(tail)
    return tuple(out)
  return None
 def freeze(t):return t if isinstance(t,int) else (t[0],tuple(freeze(c) for c in t[1]))
 edits=rec(freeze(tree),0,tuple([e]*len(strings)))
 if edits is None:return None
 corrected=[list(s) for s in strings]
 for b,p,c in edits:corrected[b][p]=c
 corrected=[''.join(s) for s in corrected]
 assert exact(corrected,tree)
 assert all(sum(cls[x]!=cls[y] for x,y in zip(s,t))<=e for s,t in zip(strings,corrected))
 return corrected

def exact(strings,tree=TREE):
 def check(t):
  if isinstance(t,int):return True
  d,ch=t;ls=leaves(t)
  return len({strings[b][:d] for b in ls})==1 and len({strings[leaves(c)[0]][d] for c in ch})==len(ch) and all(check(c) for c in ch)
 return check(tree)
