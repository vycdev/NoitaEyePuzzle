"""Fourteen finite-state puzzle proposals, not card-deck schedules.

Public resets: start, cells28 and36, and the declared copied-source start.
They are model assumptions charged prospectively, not inferred Eye words.
Each finite rule has one hidden S83 glyph naming. PORT rules pay for all
context banks and nine arbitrary body charts as well as common naming.
"""
from m102_1181_common import *
B=tuple(pow(a+1,5,83) for a in range(27))
FINITE={'TABLET16':16,'BELL24':24,'KNIGHT83':83,'XORSHIFT127':127,'LCGCARRY83':83,'CUBE24':24,'RUNOMETER4':4,'TETRIS81':81,'BRAILLE64':64,'JUGGLE20':20,'TURTLE8':8,'VORONOI27':27}
PORT={'ROOKPORT1':1,'RUNOPORT2':2}
DESIGNS=list(FINITE)+list(PORT)
defs(ROOT/'scripts/m97_1149_models.py',{'chart'},globals())

def reset(b,t):return t in (0,28,36,ALIGN[b])
def perm(seed):
 p=list(range(83));random.Random(seed).shuffle(p);return p

def key_draw(name,seed):
 r=random.Random(seed);sigma=perm(seed^0x11810000)
 return dict(sigma=sigma,bank_seed=seed^0x11810001,charts=[perm(r.getrandbits(64)) for _ in range(9)]) if name in PORT else dict(sigma=sigma)

@lru_cache(None)
def board():return tuple((x,y) for y in range(10) for x in range(9))[:83]
@lru_cache(None)
def knight_order(s):
 pts=board();origin=pts[s];d={origin:0};q=collections.deque([origin]);available=set(pts)
 while q:
  x,y=q.popleft()
  for dx,dy in ((1,2),(2,1),(-1,2),(-2,1),(1,-2),(2,-1),(-1,-2),(-2,-1)):
   z=(x+dx,y+dy)
   if z in available and z not in d:d[z]=d[(x,y)]+1;q.append(z)
 assert len(d)==83
 return sorted(range(83),key=lambda x:(d[pts[x]],pts[x][1],pts[x][0]))
def xs(v):
 v&=127;v^=(v<<3)&127;v^=v>>5;v^=(v<<1)&127;return v&127
@lru_cache(None)
def bells():return tuple(itertools.permutations(range(4)))
@lru_cache(None)
def cube():
 # Proper orientations of a cube, represented by signed coordinate axes.
 out=[]
 for p in itertools.permutations(range(3)):
  parity=(-1)**sum(p[i]>p[j] for i in range(3) for j in range(i+1,3))
  for signs in itertools.product((-1,1),repeat=3):
   if parity*math.prod(signs)==1:out.append(tuple((p[i]+1)*signs[i] for i in range(3)))
 assert len(set(out))==24;return tuple(out)
@lru_cache(None)
def juggle_states():return tuple(x for x in range(64) if x.bit_count()==3)
@lru_cache(None)
def table(name):
 S=FINITE[name];out=[];nxt=[]
 for s in range(S):
  if name=='TABLET16':order=sorted(range(83),key=lambda x:(((x&15)^s).bit_count(),(x*17+s*11)%83))
  elif name=='BELL24':
   row=bells()[s];order=sorted(range(83),key=lambda x:(sum(((x>>(2*j))&3)*(row[j]+1) for j in range(4)),x))
  elif name=='KNIGHT83':order=knight_order(s)
  elif name=='XORSHIFT127':order=sorted(range(83),key=lambda x:(xs((x+1)^(s+1)),x))
  elif name=='LCGCARRY83':order=[(17*s+3*a)%83 for a in range(83)]
  elif name=='CUBE24':
   o=cube()[s];order=sorted(range(83),key=lambda x:(sum(o[j]*((x//(5**j))%5-2) for j in range(3)),x))
  elif name=='RUNOMETER4':order=[(x+23*s)%83 for x in range(83)]
  elif name=='TETRIS81':
   h=[s//(3**j)%3 for j in range(4)];order=sorted(range(83),key=lambda x:(sum(h[j]*((x>>(j+1))&7) for j in range(4)),(19*x+s)%83))
  elif name=='BRAILLE64':order=sorted(range(83),key=lambda x:(((x&63)^s).bit_count(),x^s))
  elif name=='JUGGLE20':
   m=juggle_states()[s];order=sorted(range(83),key=lambda x:(((x&63)^m).bit_count(),(x*29+s)%83))
  elif name=='TURTLE8':order=[(x*(2*s+1)+s*s)%83 for x in range(83)]
  elif name=='VORONOI27':
   u,v=board()[3*s];order=sorted(range(83),key=lambda x:((board()[x][0]-u)**2+2*(board()[x][1]-v)**2,x))
  assert sorted(order)==list(range(83))
  emit=[order[a] if name in ('KNIGHT83','LCGCARRY83','VORONOI27') else order[B[a]] for a in range(27)]
  dest=[]
  for a in range(27):
   if name=='TABLET16':z=(((s<<1)|(s>>3))^((a+1) if a%2==0 else 15-(a%16)))&15
   elif name=='BELL24':
    r=list(bells()[s]);j=a%3;r[j],r[j+1]=r[j+1],r[j];z=bells().index(tuple(r))
   elif name=='KNIGHT83':z=order[a]
   elif name=='XORSHIFT127':z=(xs((s+1)^(a+1))-1)%127
   elif name=='LCGCARRY83':z=(17*s+a+1)%83
   elif name=='CUBE24':
    o=cube()[s];o=tuple(o[(j+1)%3] for j in range(3)) if a%2==0 else (o[0],-o[2],o[1]);z=cube().index(o)
   elif name=='RUNOMETER4':z=0 if ABC[a] in 'aeiouy' else 1+(a%3)
   elif name=='TETRIS81':
    c=a%4;old=s//(3**c)%3;z=s+(((old+1+a//4%2)%3)-old)*3**c
   elif name=='BRAILLE64':z=(((s<<1)|(s>>5))^(a+1))&63
   elif name=='JUGGLE20':
    m=juggle_states()[s];options=[(m>>1)|(1<<(h-1)) for h in range(1,7) if not ((m>>1)>>(h-1)&1)] if m&1 else [m>>1];z=juggle_states().index(options[a%len(options)])
   elif name=='TURTLE8':z=(s+((a%7)-3))%8
   elif name=='VORONOI27':z=a
   dest.append(0 if a in (25,26) else z)
  assert len(set(emit))==27 and all(0<=v<S for v in dest)
  out.append(emit);nxt.append(dest)
 return out,nxt

@lru_cache(maxsize=150000)
def bank(seed,context):
 h=hashlib.sha256((str(seed)+':'+','.join(map(str,context))).encode()).digest();r=random.Random(int.from_bytes(h,'big'));return tuple(r.sample(range(83),27))

def raw_encode(name,key,pt):
 rows=[]
 if name in FINITE:T,N=table(name)
 for b,row in enumerate(pt):
  s=0;ctx=();out=[]
  for t,a in enumerate(row):
   if reset(b,t):s=0;ctx=()
   if name in PORT:
    z=bank(key['bank_seed'],ctx)[a];ctx=() if a in (25,26) else (ctx+(z,))[-PORT[name]:]
   else:z=T[s][a];s=N[s][a]
   out.append(z)
  rows.append(out)
 return rows

def encode(name,key,pt,commuting=False):
 raw=raw_encode(name,key,pt);rows=[]
 for b,row in enumerate(raw):
  C=[(x+7*b)%83 for x in range(83)] if commuting else (key['charts'][b] if name in PORT else chart(b))
  rows.append([key['sigma'][z if t<49 else C[z]] for t,z in enumerate(row)])
 return rows

def explicit_encode(name,key,pt):
 # Replay explicit PORT keys without the seeded production bank routine.
 if name not in PORT:return encode(name,key,pt)
 rows=[];sigma=key['sigma'];charts=key['charts'];order=PORT[name]
 for b,row in enumerate(pt):
  context=();out=[]
  for t,a in enumerate(row):
   if reset(b,t):context=()
   k=','.join(map(str,context));z=key['banks'][k][a]
   out.append(sigma[z if t<49 else charts[b][z]])
   context=() if a in (25,26) else (context+(z,))[-order:]
  rows.append(out)
 return rows

def random_packet(seed,conditioned=False):
 r=random.Random(seed)
 if not conditioned:return [[r.randrange(83) for _ in range(n)] for n in L]
 cc,neq=union_geometry(copies=[]);nb=collections.defaultdict(set)
 for x,y in neq:nb[x].add(y);nb[y].add(x)
 for row in cc:
  for x,y in zip(row,row[1:]):nb[x].add(y);nb[y].add(x)
 vals={}
 for row in cc:
  for x in row:
   if x not in vals:vals[x]=r.choice([g for g in range(83) if g not in {vals[y] for y in nb[x] if y in vals}])
 return [[vals[x] for x in row] for row in cc]

def prefix(ct,h):
 rows=[]
 for row in ct:
  if h<=0:break
  rows.append(row[:h]);h-=len(rows[-1])
 return rows
