"""Frozen serial synthetic screen; all task outputs are owned by step932."""
from a30_legal_gate936_common import *
from a30_legal_gate936_reference import expand
from a30_legal_gate936_physical import rebuild_key,physical_encrypt
import gzip,urllib.request

class Hit(C.Structure):
 _fields_=[(x,C.c_int)for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
FIELDS=['i','j','s','t','u','v','d','n','rich','literal']
def build():
 clock('stage2_build_before');t=time.monotonic()
 for name in ['counter','independent']:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/f'scripts/a30_legal_gate936_{name}.cpp'),'-o',str(G/f'{name}.dylib')],check=True)
 charge('stage2_build',time.monotonic()-t);clock('stage2_build_complete')
class Counter:
 def __init__(self):
  self.lib=C.CDLL(str(G/'counter.dylib'));self.lib.discover.argtypes=[C.c_void_p,C.c_void_p,C.c_int];self.lib.self932.argtypes=[C.c_void_p,C.c_void_p,C.c_int]
  self.lib.encode932.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
 def encode(self,pt,k):
  A=len(k['read']);d=(C.c_int*83)(*k['deck']);r=(C.c_int*A)(*k['read']);a=(C.c_int*(A*83))(*sum(k['actions'],[]));s=(C.c_int*83)(*k['S']);out=[]
  for body in pt:
   p=(C.c_int*len(body))(*body);q=(C.c_int*len(body))();self.lib.encode932(p,len(body),d,r,a,A,q);out.append(list(q))
  return out
 def count(self,ct,selfmode=False):
  a=(C.c_int*1027)(*sum(ct,[]));h=(Hit*4096)();n=(self.lib.self932 if selfmode else self.lib.discover)(a,h,4096);assert n>=0,'COUNTER_CAP'
  return [{f:int(getattr(x,f))for f in FIELDS}for x in h[:n]]

def partition(a,b):
 f={};inv={}
 for x,y in zip(a,b):
  if x in f and f[x]!=y or y in inv and inv[y]!=x:return False
  f[x]=y;inv[y]=x
 return True
def groups(pad,headers=True):
 parent=list(range(1027))
 def find(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def join(x,y):
  a,b=find(x),find(y)
  if a!=b:parent[max(a,b)]=min(a,b)
 if headers:
  for i,j,n in TREE:
   for z in range(n):join(OFF[i]+z,OFF[j]+z)
 for h in form()['passages']:
  for z in range(-pad,h['length']):join(OFF[h['i']]+h['start']+z,OFF[h['j']]+h['other_start']+z)
 g=collections.defaultdict(list)
 for z in range(1027):g[find(z)].append(z)
 return list(g.values())
def project(pt,pad):
 flat=sum(pt,[]);out=flat[:]
 for g in groups(pad):
  for z in g:out[z]=flat[g[0]]
 return split(out)
BOOKS={30:10481};BOOKCACHE={}
def provision():
 clock('stage2_sources_before');rows=[]
 forbidden={1661,219,74,120,13663,10863,76,36190,45046,161,1342,46,145,55,280,829}
 assert not set(BOOKS.values())&forbidden
 for A,bid in BOOKS.items():
  p=G/f'books/pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=60).read())
  raw=p.read_text(encoding='utf-8-sig');s=re.search(r'\*\*\* START OF .*?\*\*\*',raw);e=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert s and e
  title=re.search(r'^Title:\s*(.*)',raw,re.M);text=normalize(raw[s.end():e.start()],A);out=G/f'books/text{bid}.txt';out.write_text(text)
  rows.append(dict(A=A,book=bid,title=title.group(1)if title else None,url=url,raw_sha256=sha(p),normalized_sha256=sha(out),characters=len(text),disjoint_918_923_926=True))
 write(R/'BOOKS.json',rows);clock('stage2_sources_complete',books=len(rows))
def book(A):
 if A not in BOOKCACHE:
  text=(G/f'books/text{BOOKS[A]}.txt').read_text();BOOKCACHE[A]=(text,[i for i,c in enumerate(text)if i==0 or text[i-1]==' '])
 return BOOKCACHE[A]
TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
def source(A,seed):
 text,starts=book(A);rng=random.Random(seed);abc=alphabet(A);out=['']*9
 def grow(node,start,exclude=()):
  if isinstance(node,int):ids=[node];end=L[node];children=[]
  else:ids,end,children=node
  for attempt in range(1000):
   pos=rng.choice(starts)
   if pos+end-start<len(text)and abc.index(text[pos])not in exclude:break
  else:raise ValueError('WORD_WINDOW_EXHAUSTED')
  piece=text[pos:pos+end-start]
  for b in ids:out[b]+=piece
  seen=[]
  for child in children:seen.append(grow(child,end,seen))
  return abc.index(piece[0])
 grow(TOPO,0);pt=[[abc.index(c)for c in body]for body in out]
 assert all(pt[i][:n]==pt[j][:n]and pt[i][n]!=pt[j][n]for i,j,n in TREE)
 return pt

def mapmetrics(hits):
 parent=list(range(1027))
 def find(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 intervals=collections.defaultdict(list)
 for h in hits:
  intervals[h['i'],h['j'],h['d']].append((h['s'],h['t']))
  for z in range(h['n']):
   a,b=find(OFF[h['i']]+h['s']+z),find(OFF[h['j']]+h['u']+z);parent[b]=a
 M=0
 for spans in intervals.values():
  last=-1
  for lo,hi in sorted(spans):
   if lo>=last:M+=1
   last=max(last,hi)
 g=collections.defaultdict(list)
 for z in range(1027):g[find(z)].append(z)
 ng=[v for v in g.values()if len(v)>1];body=lambda x:next(i for i in range(9)if OFF[i]<=x<OFF[i]+L[i])
 usedb={body(z)for v in ng for z in v};conf=all({body(z)for z in v}<={0,1,2}or{body(z)for z in v}<={4,6,7,8}for v in ng)
 Rn=sum(map(len,ng));Jn=len(ng);largest=max(map(len,ng),default=1);unused=9-len(usedb)
 return dict(M=M,R=Rn,J=Jn,largest=largest,unused=unused,confined=conf,MAPW=M>=12 and 327<=Rn<=399 and 100<=Jn<=122 and largest<=5 and unused>=2 and conf)
def covered(hits,h,length=None):
 n=h['length']if length is None else length
 return any(x['i']==h['i']and x['j']==h['j']and x['d']==h['offset']and x['n']>=25 and x['d']!=0 and min(x['t'],h['start']+n)-max(x['s'],h['start'])>=25 for x in hits)
