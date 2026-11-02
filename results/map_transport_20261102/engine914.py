"""Transport forecast, pinned adapters, measured maps. All coordinates zero-based."""
from common901 import *
import ast,ctypes as C,random,copy,types,importlib.util,re,itertools
sys.path.insert(0,str(P/'pinned'))
from observe901 import pack,I,Hit,NAT,OBS,source,observe,windows
from keys901 import key,bases,encode
import source901 as rw
ALPH=rw.ALPH

def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
r892=load('r892',P/'pinned/rebuild892.py');renderer=load('renderer914',P/'pinned/renderer893.py');sys.modules['copied893']=renderer;gene=load('gene914',P/'pinned/pinned893.py')
def ast_defs(path,ns,names=None):
 tr=ast.parse(Path(path).read_text());nodes=[n for n in tr.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and(names is None or n.name in names)];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
fac=dict(r=renderer,g=gene,copy=copy,itertools=itertools,math=math)
ast_defs(P/'pinned/study906.py',fac,{'topology','quantiles','redepth','factorial_tree','supply','generate','make_null'})

class Books:
 def __init__(self):
  self.books=json.loads(r892.BOOK_PATH.read_text());self.words={str(b['book']):r892.norm(b['text']).split()for b in self.books}
 def get(self,index,untouched=False):
  assert not untouched,'No Newton cells';lang='en'if index%2==0 else'fi';bs=[b for b in self.books if b['language']==lang];b=bs[(index//2)%len(bs)];return lang,b['book'],self.words[str(b['book'])]

def getbook(label,index=0):
 if label=='study':return rw.getbook(label,index)
 assert label=='Morris','No Newton generation';pin=json.loads((ROOT/'results/record_window_redteam3_20261102/BOOKS.json').read_text())['books']['U2'];path=ROOT/pin['path'];assert sha(path)==pin['sha256'];return dict(label='Morris_pg2565',lang='en',words=rw.normalize(path.read_text(),'en').split(),A=27)

# Exact894 functions, with isolated common namespace. Only seed address is fresh.
class UF:
 def __init__(self,n=1027):self.p=list(range(n))
 def root(self,a):
  while self.p[a]!=a:self.p[a]=self.p[self.p[a]];a=self.p[a]
  return a
 def union(self,a,b):
  a,b=self.root(a),self.root(b)
  if a!=b:self.p[max(a,b)]=min(a,b)
def seed894(*tags):return int.from_bytes(hashlib.sha256('|'.join(map(str,['914','894',*tags])).encode()).digest()[:8],'little')
F=types.ModuleType('law894_isolated');F.__dict__.update(dict(L=L,OPEN=OPEN,TREE=TREE,GROUPS=list(FRONTIERS),UF=UF,random=random,seed=seed894,collections=collections,re=re,copy=copy,math=math,itertools=itertools,datetime=datetime,START=START,BOOKS=json.loads(r892.BOOK_PATH.read_text()),WORDS={}))
ast_defs(P/'pinned/law894.py',F.__dict__)
F.SETTINGS={law:[dict(id=f'{law}_{n}_{w}_{v}',law=law,count=n,words=w,variant=v)for n in(2,3)for w in(4,5,6)for v in(0,1)]for law in('C1','G3L')}
def maprow894(s):return dict(MAPW=literal_map(s['pt'])['MAPW'])
def depths894(pt):
 z=[[0]*6 for _ in BINS]
 for a,b,f in TREE:
  depth=0
  for t in range(f+1,min(L[a],L[b],f+65)):
   depth=depth+1 if pt[a][t]==pt[b][t]else 0;bi=next(i for i,(lo,hi)in enumerate(BINS)if lo<=t-f<=hi);z[bi][min(depth,5)]+=1
 return z
S894=dict(F=F,L=L,OPEN=OPEN,TREE=TREE,GROUPS=list(FRONTIERS),random=random,seed=seed894,collections=collections,copy=copy,math=math,digest=lambda x:hashlib.sha256(canonical(x).encode()).hexdigest(),depths=depths894,maprow=maprow894,INPUTS=['public book','body lengths','supplied opening tree','C1_2_5_0','law','seed'],SPEC=F.SETTINGS['C1'][2],BYID={'RW_HEADER_W9_H32':dict(id='RW_HEADER_W9_H32',law='RW_HEADER',width=9,H=32,S=0)})
S894['SPEC']=next(x for x in F.SETTINGS['C1']if x['id']=='C1_2_5_0')
S894['CS']=types.SimpleNamespace(literal_windows=lambda pt:[(a,b,j-i,i,i+n)for a,b,i,j,n in windows(pt)])
ast_defs(P/'pinned/source894.py',S894)

def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def cuts(pt):return [max((lcp(pt[i],pt[j])for i in range(j)),default=0)for j in range(9)]
def merge(ws):
 grouped=collections.defaultdict(list)
 for i,j,s,e,d in ws:grouped[i,j,d].append((s,e))
 out=[]
 for(i,j,d),spans in sorted(grouped.items()):
  for s,e in sorted(spans):
   if out and out[-1][0:2]==[i,j]and out[-1][4]==d and s<out[-1][3]:out[-1][3]=max(e,out[-1][3])
   else:out.append([i,j,s,e,d])
 return out

def map_from_windows(ws,frontiers=FRONTIERS,do_merge=True):
 parent=list(range(1027));used=set()
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for i,j,s,e,d in ws:
  for t in range(s,e):
   x,y=root(OFF[i]+t),root(OFF[j]+t+d)
   if x!=y:parent[y]=x
 groups=collections.defaultdict(list)
 for b,n in enumerate(L):
  for t in range(n):groups[root(OFF[b]+t)].append(b)
 gg=[v for v in groups.values()if len(v)>1];R=sum(map(len,gg));J=len(gg);largest=max(map(len,gg),default=0);unused=9-len({b for v in gg for b in v});conf=all(any(set(v)<=set(g)for g in frontiers)for v in gg)
 M=len(merge(ws))if do_merge else len(ws);tests=dict(M=M>=12,largest=largest<=5,unused=unused>=2,confinement=conf,R=327<=R<=399,J=100<=J<=122)
 return dict(MAPW=all(tests.values()),M=M,R=R,J=J,largest=largest,unused=unused,confined=conf,failures=[k for k,v in tests.items()if not v])

def literal_map(pt,frontiers=FRONTIERS):return map_from_windows([[a,b,s,s+n,t-s]for a,b,s,t,n in windows(pt)],frontiers)
def discover(ct):
 a,_=pack(ct);hits=(Hit*4000)();n=NAT.discover(a,hits,4000);assert n>=0
 return [[h.i,h.j,h.s,h.t,h.d]for h in hits[:n]]
def cipher_map(ct,frontiers=FRONTIERS):
 ws=discover(ct);return map_from_windows(ws,frontiers),ws

FC=C.CDLL(str(G/'forecast914.dylib'));FC.runs914.argtypes=[C.POINTER(I),I,C.POINTER(I),I]
def literal_runs(pt,minimum=1):
 a,_=pack(pt);cap=6000
 while True:
  out=(I*(5*cap))();n=FC.runs914(a,minimum,out,cap)
  if n>=0:break
  cap*=2;assert cap<=96000,'literal-run capacity'
 return [list(out[5*i:5*i+5])for i in range(n)]
def forecast(pt,frontiers=FRONTIERS,window=3):
 # Key-free forced-core model: no measured ciphertext or test key is accepted.
 cut=cuts(pt);ws=[]
 for i,j,s,e,d in literal_runs(pt,24):
  start=max(s+window,cut[i],cut[j]-d)
  if e-start>=24:ws.append([i,j,start,e,d])
 return map_from_windows(ws,frontiers),merge(ws)

def numeric(texts,lang):return [[ALPH[lang].index(c)for c in s]for s in texts]
def sources(cell,index,stage,books,with_null=True):
 tag=f'914|{stage}|{cell}|{index}'
 if cell in ('a','validation_RW'):
  bk=getbook('Morris')if cell=='a'else getbook('study',index);s=rw.build(bk,'HDR_I',tag+'|source');q,nr=rw.null(s,bk,tag+'|null')if with_null else(None,None);return s['pt'],q,dict(source=s,null_receipt=nr,language=s['language'],A=s['A'],frontiers=FRONTIERS)
 if cell=='b':
  s=S894['source']('RW_HEADER_W9_H32',seed(tag+'|source'),index);n=S894['textnull'](s,seed(tag+'|null'))if with_null else None;return s['pt'],n['pt']if n else None,dict(source=s,null_receipt=n,language=s['language'],A=s['A'],frontiers=FRONTIERS)
 if cell.startswith('d_'):
  name='TEYE_DGEN'if cell=='d_topology'else'TGEN_DGEN';s=fac['generate']('C1',name,index,tag,books);q=fac['make_null'](s,tag+'|null')if with_null else None;front=[g for g in s['frontier']if len(g)>1]
 else:
  law='C1'if cell in ('c_C1','validation_C1')else'G3L';s=r892.generate(law,index,'914|'+stage,books);q=r892.null(s,'914|'+stage+'|null')if with_null else None;front=FRONTIERS
 lang=s['language'];return numeric(s['texts'],lang),numeric(q['texts'],lang)if q else None,dict(source=s,null_receipt=q,language=lang,A=len(ALPH[lang]),frontiers=front)

def source_map(pt,meta):
 s=meta['source'];front=meta['frontiers']
 if 'texts'not in s:return literal_map(pt,front)
 if 'tree'in s:gene.bind(s['tree']);rr=renderer
 else:rr=r892
 m,w=rr.count(s['texts']);ours=map_from_windows([[i,j,a,a+n,b-a]for i,j,a,b,n in w],front)
 assert ours['MAPW']==rr.passes(m)
 for k in ['M','R','J','largest','unused','confined']:assert ours[k]==m[k],(k,ours,m)
 return ours
