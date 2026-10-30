"""Exact rational aggregation of the shared 197 key enumeration stream."""
import collections,itertools,json
from fractions import Fraction as Q
from pathlib import Path
from tc365 import coefficient
from scorer365 import likelihood
from physical365 import encrypt

def canonical(seq):
 d={};return tuple(d.setdefault(x,len(d)) for x in seq)
def split(t,lens):
 if len(t)!=sum(lens):raise ValueError('truncated text')
 it=iter(t);return [list(itertools.islice(it,n)) for n in lens]
def distance(a,b):return min(sum(x!=perm[y] for x,y in zip(a,b)) for perm in itertools.permutations(range(3)))
def census(path,params,ct,expected):
 lengths=params['lengths']; q=split(canonical(v for row in ct for v in row),lengths)
 masses=collections.defaultdict(Q);witness={};count=0;seen=set()
 for line in Path(path).read_text().splitlines():
  fields=line.split('\t')
  if len(fields)!=6:raise ValueError('truncated census row')
  state,encoded,n,s,r,pairs=fields
  if (state,encoded) in seen:raise ValueError('duplicate census row')
  seen.add((state,encoded));state=int(state);n=int(n)
  if n<=0:raise ValueError('invalid count')
  text=tuple(map(int,encoded));s=list(map(int,s.split(',')));r=list(map(int,r.split(',')));pairs=list(map(int,pairs.split(',')))
  if len(pairs)!=6:raise ValueError('bad witness')
  actions=[];factors=[]
  for i in range(3):
   x,y=pairs[2*i:2*i+2];u=s[:];u[x],u[y]=u[y],u[x];actions.append(u);factors.append([[x,y]])
  key={'n':7,'a':3,'m':1,'S':s,'read':r,'F':r[:],'deck':list(range(7)),'actions':actions,'pairs':factors}
  if encrypt(key,split(text,lengths))!=q:raise ValueError('invalid census witness')
  k=state//100;nf=state//10%10;ng=state%10
  masses[text]+=n*coefficient(k,nf,ng);witness.setdefault(text,key);count+=n
 if count!=expected:raise ValueError('census count mismatch')
 sources={text:likelihood(params,split(text,lengths)) for text in masses}
 weights={t:masses[t]*s for t,s in sources.items() if s};z=sum(weights.values(),Q())
 post={t:w/z for t,w in weights.items()} if z else {}
 balls={x:sum((v for y,v in post.items() if distance(x,y)<=9),Q()) for x in post}
 upper={x:sum((v for y,v in post.items() if distance(x,y)<=18),Q()) for x in post}
 mx=max(post.values(),default=Q());bx=max(balls.values(),default=Q())
 return {'counts':count,'masses':masses,'sources':sources,'posterior':post,'z':z,'map':min((t for t,v in post.items() if v==mx),default=None),'map_mass':mx,'center':min((t for t,v in balls.items() if v==bx),default=None),'ball':bx,'upper':max(upper.values(),default=Q()),'witnesses':witness}

def wire(d):
 return {'counts':d['counts'],'masses':{''.join(map(str,k)):str(v) for k,v in sorted(d['masses'].items())},'sources':{''.join(map(str,k)):str(v) for k,v in sorted(d['sources'].items())},'posterior':{''.join(map(str,k)):str(v) for k,v in sorted(d['posterior'].items())},'z':str(d['z']),'map':list(d['map']) if d['map'] is not None else None,'map_mass':str(d['map_mass']),'center':list(d['center']) if d['center'] is not None else None,'ball':str(d['ball']),'upper':str(d['upper'])}
