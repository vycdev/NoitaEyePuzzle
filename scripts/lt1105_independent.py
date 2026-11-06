"""Separate literal puzzle checker; no production decoder/model imports."""
from lt1105_common import *
def physical_word(m,pt,fixed=False):
 out=[];traces=[]
 for b,row in enumerate(pt):
  perm=list(range(m['n']));fixedsites=[(v+m['switch'])%m['n'] for v in m['bank']]
  rr=sorted([v for v in range(m['n']) if v not in fixedsites],key=lambda v:((v*v+(b+1)*v)%m['n'],v))
  if b:
   for j,v in enumerate(rr):perm[v]=rr[(j+7*b+1)%len(rr)]
  k=0;body=[];ss=[]
  for t,a in enumerate(row):
   ss.append(k);v=(m['bank'][a]+t+k)%m['n'];body.append(v if t<m['switch'] else perm[v]);k+=int(not fixed and a in m['R'])
  out.append(body);traces.append(ss)
 return out,traces

def trial_inverse(m,ct,sigma,fixed=False):
 # Deliberately builds the entire trial source alphabet at each character.
 out=[];traces=[]
 for b,row in enumerate(ct):
  pt=[];k=0;ss=[]
  for t,y in enumerate(row):
   got=[]
   for a in range(m['A']):
    body,_=physical_word(m,[[]]*b+[pt+[a]],fixed)
    if sigma[body[b][-1]]==y:got.append(a)
   if len(got)!=1:return None
   ss.append(k);pt.append(got[0]);k+=int(not fixed and got[0] in m['R'])
  out.append(pt);traces.append(ss)
 return dict(text=out,tick_counts=traces)

def brute(m,ct):
 # First independent exhaustive axis: every naming, with a literal prefix inverse.
 keys=set();legal=0
 for sig in itertools.permutations(range(m['n'])):
  # Faster scalar reconstruction: precompute every possible source-prefix word.
  rows=[];ok=True
  for b,row in enumerate(ct):
   node=PREFIX[(canon(m),b,len(row))]
   pt=[]
   for y in row:
    choices=[(a,ch) for a,(x,ch) in node.items() if sig[x]==y]
    if not choices:ok=False;break
    a,node=choices[0];pt.append(a)
   if not ok:break
   rows.append(pt)
  if ok:keys.add(tuple(map(tuple,rows)));legal+=1
 # Second independent exhaustive axis: every binary tick sequence, with all
 # source sequences compatible with that sequence and one shared bijection.
 texts=set();seen_ticks=set();cells=sum(map(len,ct));lengths=list(map(len,ct))
 for flat in itertools.product(range(m['A']),repeat=cells):
  pt=[];off=0
  for length in lengths:pt.append(list(flat[off:off+length]));off+=length
  ticks=tuple(int(a in m['R']) for a in flat);seen_ticks.add(ticks)
  physical,_=physical_word(m,pt);mp={};rev={};ok=True
  for x,y in zip(sum(physical,[]),sum(ct,[])):
   if (x in mp and mp[x]!=y) or (y in rev and rev[y]!=x):ok=False;break
   mp[x]=y;rev[y]=x
  if ok:texts.add(tuple(map(tuple,pt)))
 assert texts==keys
 return keys,dict(namings=math.factorial(m['n']),legal_namings=legal,source_words=m['A']**cells,binary_tick_sequences=len(seen_ticks))
PREFIX={}
def prepare_prefix(m,b,length):
 def grow(pt):
  if len(pt)==length:return {}
  z={}
  for a in range(m['A']):
   w,_=physical_word(m,[[]]*b+[pt+[a]]);z[a]=(w[b][-1],grow(pt+[a]))
  return z
 PREFIX[(canon(m),b,length)]=grow([])
