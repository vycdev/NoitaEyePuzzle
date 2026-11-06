"""Exact design-specific natural bridges, not the inherited heuristic builder."""
from m94_1131_models import *
def offset_order(length,seed):
 rng=random.Random(seed);start=rng.randrange(length);stride=rng.randrange(1,length+1)
 while math.gcd(stride,length)!=1:stride=stride%length+1
 for i in range(length):yield (start+i*stride)%length

def base_source(corpus,seed):
 # This independent union constructor only lays out natural windows. It never
 # examines emitted glyphs or reuses the1054/1076 bridge algorithm.
 offsets=[sum(L[:i]) for i in range(9)];parent=list(range(sum(L)))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def join(a,b):parent[root(b)]=root(a)
 for i,j,f in TREE:
  for t in range(f):join(offsets[i]+t,offsets[j]+t)
 for i,s,j,t,n in COPIES:
  for d in range(-1,n):join(offsets[i]+s+d,offsets[j]+t+d)
 for t in [*range(29,32),*range(37,49)]:join(t,offsets[1]+t)
 # E1/W1 equal source outside two five-character substitutions.
 special={root(offsets[1]+t) for t in [*range(24,29),*range(32,37)]}
 loc=collections.defaultdict(list)
 for b,n in enumerate(L):
  for t in range(n):loc[root(offsets[b]+t)].append((b,t))
 neq=collections.defaultdict(set)
 for i,j,f in TREE:
  a,b=root(offsets[i]+f),root(offsets[j]+f);assert a!=b;neq[a].add(b);neq[b].add(a)
 value={};windows=[];draws=0
 for b,n in enumerate(L):
  t=0
  while t<n:
   r=root(offsets[b]+t)
   if r in value or r in special:t+=1;continue
   seq=[r]
   while t+len(seq)<n:
    d=len(seq);nr=root(offsets[b]+t+d)
    if nr in value or nr in special or nr in seq or loc[nr]!=[(j,s+d) for j,s in loc[r]]:break
    seq.append(nr)
   # Exhaust one seeded permutation of ALL possible corpus offsets. A failure
   # is an exact finite-window source certificate, never a stochastic cap.
   for pos in offset_order(len(corpus)-len(seq)+1,seed+100003*b+101*t):
    vals=[ALPH.index(c) for c in corpus[pos:pos+len(seq)]];proposal=value|dict(zip(seq,vals));draws+=1
    if all(proposal[a]!=proposal[q] for a in seq for q in neq[a] if q in proposal):break
   else:raise ValueError('EXACT_BASE_SOURCE_DOMAIN_EMPTY')
   value.update(zip(seq,vals))
   for bb,tt in loc[r]:windows.append(dict(body=bb,start=tt,length=len(seq),offset=pos))
   t+=len(seq)
 for t in [*range(24,29),*range(32,37)]:value[root(offsets[1]+t)]=value[root(t)]
 pt=[[value[root(offsets[b]+t)] for t in range(n)] for b,n in enumerate(L)]
 return pt,dict(seed=seed,windows=windows,base_draws=draws,source_law='Verbatim normalized training-prose windows; shared opening/copy union layout is constructed here; one preceding letter per copied block is also shared. E1/W1 have two natural five-character substitutions. All artificial joins are explicit.')

@lru_cache(None)
def natural_fives(corpus):
 # Exact distinct five-gram domain, with a canonical first offset per word.
 d={}
 for p in range(len(corpus)-4):d.setdefault(corpus[p:p+5],p)
 return tuple((tuple(map(ALPH.index,w)),p) for w,p in sorted(d.items()))

def mask_construct(model,k,seed,corpus):
 pt,prov=base_source(corpus,seed);domain=natural_fives(corpus);bridges=[]
 for gap,start in enumerate([24,32]):
  # Full entering state and the full state at the rejoin are computed using
  # THIS model. No approximation by an endpoint glyph is used.
  ct,states=encode(model,[k,1,0],pt,trace=True);target=ct[0][start:start+5];goal=relevant(model,states[0][start+5]);entry=states[1][start]
  tested=0;winner=None;proof_digest=hashlib.sha256()
  for j in offset_order(len(domain),seed+700001+gap):
   chars,pos=domain[j];tested+=1
   if start==24 and (chars[0]==pt[0][24] or chars[0]==pt[2][24]):continue
   state=entry;out=[]
   for d,a in enumerate(chars):z,state=step(model,k,state,a,start+d);out.append(z)
   # Four differing emissions, then an equal emission and a truly equivalent
   # entering state for the entire copied continuation.
   good=all(out[d]!=target[d] for d in range(4)) and out[4]==target[4] and relevant(model,state)==goal
   proof_digest.update(bytes([int(good)]))
   if good:winner=(chars,pos);break
  row=dict(start=start,end=start+5,domain_size=len(domain),tested=tested,found=winner is not None,entry=relevant(model,entry),goal=goal,checked_digest=proof_digest.hexdigest())
  if winner is None:
   return None,dict(**prov,bridges=bridges+[row],status='EXACT_FINITE_BRIDGE_EMPTY',scope='Every distinct five-character window in the declared development corpus exhausted at this frozen entering/base state and k. This does not exclude arbitrary source strings or the general mechanism.'),None
  chars,pos=winner;pt[1][start:start+5]=chars;row['offset']=pos;bridges.append(row);prov['windows'].append(dict(body=1,start=start,length=5,offset=pos,bridge=True))
 ct=encode(model,[k,1,0],pt)
 checks=dict(mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,forks=all(lcp(ct[i],ct[j])==f for i,j,f in TREE),source_forks=all(lcp(pt[i],pt[j])==f for i,j,f in TREE),natural=all(pt[w['body']][w['start']:w['start']+w['length']]==list(map(ALPH.index,corpus[w['offset']:w['offset']+w['length']])) for w in prov['windows']))
 assert all(checks.values()),(model,k,checks)
 return pt,dict(**prov,bridges=bridges,status='WITNESS',checks=checks,constructor='MASK1131 exact finite all-five-grams transition/rejoin, independent layout; no inherited random bridge cap.'),ct
