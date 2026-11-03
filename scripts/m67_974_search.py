from m67_974_common import *
import m67_974_models as M
LIB=None;DATA={}
def arr(x,typ=C.c_int):return(typ*len(x))(*x)
def lib():
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'engine.dylib'))
  LIB.lazy974.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_double,C.c_void_p,C.c_void_p,C.c_void_p]
  LIB.brute974.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p]
 return LIB

def data(m,wl,n,A,W):
 signature=(m,tuple(wl),n,A,W)
 if signature in DATA:return DATA[signature]
 decks=[M.naming(m,w,n)for w in wl];inverse=[]
 for d in decks:
  assert sorted(d)==list(range(n));inverse.append([d.index(y)for y in range(n)])
 # Each internal node denotes a literal word prefix. A terminal is a separate
 # zero-character child, preventing prefix words from being lost.
 nodes=[]
 def make(indices,prefix):
  ni=len(nodes);nodes.append(None);children=[];terminal=[i for i in indices if len(wl[i])==len(prefix)]
  if len(indices)==1:
   i=indices[0];nodes[ni]=[-1,-1,1,i]+inverse[i];return ni
  groups=collections.defaultdict(list)
  for i in indices:
   if len(wl[i])>len(prefix):groups[wl[i][len(prefix)]].append(i)
  for i in terminal:children.append(make([i],wl[i]))
  for c,ix in sorted(groups.items()):children.append(make(ix,prefix+c))
  for a,b in zip(children,children[1:]):nodes[a][1]=b
  common=[inverse[indices[0]][y]if all(inverse[i][y]==inverse[indices[0]][y]for i in indices)else-1 for y in range(n)]
  nodes[ni]=[children[0],-1,len(indices),-1]+common;return ni
 make(list(range(len(wl))),'');motion=arr([x for a in range(A)for w in range(W)for x in M.move(a,w,n,A)],C.c_ubyte)
 d=dict(decks=arr(flatten(decks)),inverse=arr(flatten(inverse)),trie=arr(flatten(nodes)),nodes=len(nodes),motion=motion,n=n,A=A,W=W,words=len(wl));DATA[signature]=d;return d

def census(m,ct,wl=None,n=83,A=27,W=27,mode=-1,fault=0,seconds=90,brute=False,capacity=20000):
 wl=M.words()if wl is None else wl;t=time.monotonic();d=data(m,wl,n,A,W);setup=time.monotonic()-t;tab=d['motion'];out=arr([0]*(capacity*5));stats=arr([0]*5,C.c_uint64);depth=arr([0]*len(ct));xs=arr(flatten(ct));lens=arr(list(map(len,ct)));tt=time.monotonic()
 if brute:num=lib().brute974(xs,lens,len(ct),n,A,W,len(wl),d['decks'],tab,capacity,out,stats,depth)
 else:num=lib().lazy974(xs,lens,len(ct),n,A,W,d['trie'],d['nodes'],tab,d['inverse'],mode,fault,capacity,seconds,out,stats,depth)
 elapsed=time.monotonic()-t;charge(('brute'if brute else'lazy')+f'_{m}_body{mode}',elapsed);keys=sorted([list(out[5*i:5*i+5])for i in range(min(num,capacity))]);complete=not stats[3];domain=len(wl)*W**4
 if complete:assert int(stats[1])==domain,('DOMAIN_PARTITION',m,list(stats),domain)
 return dict(machine=m,mode=mode,brute=brute,domain=domain,nodes=int(stats[0]),covered_keys=int(stats[1]),legal=num,capped=bool(stats[3]),status='EXHAUSTIVE'if complete else'UNKNOWN',keys=keys,depths=list(depth),depths_exact=mode>=0 or brute,seconds=elapsed,setup_seconds=setup,search_seconds=time.monotonic()-tt,fault=fault,trie_nodes=d['nodes'])
def candidates(m,ct,result,wl=None,n=83,A=27,text=True):
 rows=[];t=time.monotonic()
 for k in result['keys']:
  p=M.decode(m,k,ct,wl,n,A,text);assert p is not None and M.encode(m,k,p,wl,n,A)==M.physical_encrypt(m,k,p,wl,n,A)==ct
  rows.append(dict(key=k,plaintext=p,text_sha256=digest(p),independent_reencrypts=True))
 charge('candidate_verify_'+m,time.monotonic()-t);return rows
