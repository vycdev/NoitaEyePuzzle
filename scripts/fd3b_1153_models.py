"""Literal compression-first puzzle classes. No Eye access or historical answers.

Binary payloads use six bits per printed symbol (0..63); quinary payloads
use three digits per symbol (0..124), and a83-keyed layer is defined only
when all packed values are0..82. Every body resets compressor and layer.
"""
from fd3b_1153_common import *
import heapq
from fractions import Fraction
FREQ=[8167,1492,2782,4253,12702,2228,2015,6094,6966,153,772,4025,2406,6749,7507,1929,95,5987,6327,9056,2758,978,2360,150,1974,74,18000]
LAYERS=['SUB','ADD1','ADD2','ADD3','DIFF']

def flat(rows):return [v for r in rows for v in r]
def digs(v,q,w):return [(v//q**j)%q for j in range(w-1,-1,-1)]
def val(ds,q):
 v=0
 for d in ds:v=q*v+d
 return v

def tree(q,kind,A=27):
 weights=FREQ[:A] if kind=='ENGLISH' else [1]*A
 leaves=[(w,i,i) for i,w in enumerate(weights)];dummy=(-((A-1))%(q-1));leaves += [(0,A+i,A+i) for i in range(dummy)];heapq.heapify(leaves);nextid=A+dummy
 while len(leaves)>1:
  children=[heapq.heappop(leaves) for _ in range(q)];node=tuple(v[2] for v in children);heapq.heappush(leaves,(sum(v[0] for v in children),nextid,node));nextid+=1
 codes={}
 def visit(node,path):
  if isinstance(node,int):codes[node]=tuple(path)
  else:
   for d,z in enumerate(node):visit(z,path+[d])
 visit(leaves[0][2],[]);return {a:c for a,c in codes.items() if a<A}

def huff_encode(pt,q,kind,A=27):
 codes=tree(q,kind,A);return [d for a in pt for d in codes[a]]
def huff_decode(ds,q,kind,A=27):
 codes=tree(q,kind,A);inv={c:a for a,c in codes.items()};prefix={c[:j] for c in inv for j in range(len(c))};buf=();out=[]
 for d in ds:
  buf+=(d,)
  if buf in inv:out.append(inv[buf]);buf=()
  elif buf not in prefix:raise ValueError('INVALID_PREFIX_CODE')
 if buf:raise ValueError('UNFLUSHED_CODEWORD')
 return out

def bits(v,w):return digs(v,2,w)
def integer(ds):return val(ds,2)
def lz78_encode(pt,A=27):
 D={():0};out=[];at=0;nextid=1
 while at<len(pt):
  phrase=();j=at
  while j<len(pt) and phrase+(pt[j],) in D:phrase+=(pt[j],);j+=1
  width=max(1,(nextid-1).bit_length())
  if j==len(pt):out+=bits(D[phrase],width)+bits(A,5);at=j
  else:
   a=pt[j];out+=bits(D[phrase],width)+bits(a,5);D[phrase+(a,)]=nextid;nextid+=1;at=j+1
 return out

def lz78_decode(ds,A=27):
 D=[()];out=[];at=0
 while at<len(ds):
  width=max(1,(len(D)-1).bit_length())
  if at+width+5>len(ds):raise ValueError('LZ78_TOKEN_TAIL')
  k=integer(ds[at:at+width]);a=integer(ds[at+width:at+width+5]);at+=width+5
  if k>=len(D) or a>A:raise ValueError('LZ78_INDEX_OR_LITERAL')
  if a==A:
   if not k or at!=len(ds):raise ValueError('LZ78_TERMINAL_TOKEN')
   out+=D[k]
  else:
   phrase=D[k]+(a,)
   if phrase in D:raise ValueError('NONCANONICAL_LZ78_DUPLICATE')
   out+=phrase;D.append(phrase)
 if lz78_encode(out,A)!=ds:raise ValueError('NONCANONICAL_LZ78')
 return out

def lzw_encode(pt,A=27):
 # Fixed12-bit LZW words; clear=A, end=A+1. No implicit resets.
 D={(a,):a for a in range(A)};nextid=A+2;out=[A];w=()
 for a in pt:
  z=w+(a,)
  if z in D:w=z;continue
  out.append(D[w])
  if nextid<4096:D[z]=nextid;nextid+=1
  w=(a,)
 if w:out.append(D[w])
 out.append(A+1);return [b for x in out for b in bits(x,12)]

def lzw_decode(ds,A=27):
 if len(ds)%12:raise ValueError('LZW_WORD_ALIGNMENT')
 words=[integer(ds[i:i+12]) for i in range(0,len(ds),12)]
 if len(words)<2 or words[0]!=A or words[-1]!=A+1:raise ValueError('LZW_CLEAR_END')
 D={a:(a,) for a in range(A)};nextid=A+2;out=[];prev=()
 for code in words[1:-1]:
  if code in D:z=D[code]
  elif code==nextid and prev:z=prev+(prev[0],)
  else:raise ValueError('LZW_FORWARD_REFERENCE')
  out+=z
  if prev and nextid<4096:D[nextid]=prev+(z[0],);nextid+=1
  prev=z
 if lzw_encode(out,A)!=ds:raise ValueError('NONCANONICAL_LZW')
 return out

def lz77_encode(pt,A=27):
 # Greedy longest match in64-character window, lengths3..18; ties nearest.
 out=[];i=0
 while i<len(pt):
  best=(0,0)
  for dist in range(1,min(64,i)+1):
   n=0
   while n<18 and i+n<len(pt) and pt[i+n]==pt[i+n-dist]:n+=1
   if n>best[0]:best=(n,dist)
  n,dist=best
  if n>=3:out += [1]+bits(dist-1,6)+bits(n-3,4);i+=n
  else:out += [0]+bits(pt[i],5);i+=1
 return out

def lz77_decode(ds,A=27):
 out=[];i=0
 while i<len(ds):
  tag=ds[i];i+=1;w=10 if tag else 5
  if i+w>len(ds):raise ValueError('LZ77_TOKEN_TAIL')
  if tag:
   dist=integer(ds[i:i+6])+1;n=integer(ds[i+6:i+10])+3
   if dist>len(out):raise ValueError('LZ77_BEFORE_START')
   for _ in range(n):out.append(out[-dist])
  else:
   a=integer(ds[i:i+5])
   if a>=A:raise ValueError('LZ77_LITERAL')
   out.append(a)
  i+=w
 if lz77_encode(out,A)!=ds:raise ValueError('NONCANONICAL_LZ77')
 return out

ARITH_TOTAL=sum(FREQ);CUM=[0]
for z in FREQ:CUM.append(CUM[-1]+z)
def arith_interval(pt):
 lo=0;hi=1;den=1
 for a in pt:
  span=hi-lo;lo,hi=lo*ARITH_TOTAL+span*CUM[a],lo*ARITH_TOTAL+span*CUM[a+1];den*=ARITH_TOTAL
 return lo,hi,den

def arith_encode(pt):
 # Canonical shortest dyadic cylinder inside the final exact rational range.
 #16bit bigendian source length, legal lengths0..4095. No floating point.
 if len(pt)>4095:raise ValueError('ARITH_LENGTH_LIMIT')
 lo,hi,den=arith_interval(pt);k=0
 while True:
  base=1<<k;v=(lo*base+den-1)//den
  if (v+1)*den<=hi*base:break
  k+=1
 return bits(len(pt),16)+bits(v,k)

def arith_decode(ds):
 if len(ds)<16:raise ValueError('ARITH_HEADER')
 n=integer(ds[:16]);tag=ds[16:]
 if n>4095:raise ValueError('ARITH_LENGTH_LIMIT')
 # Midpoint of the transmitted dyadic cylinder.
 numerator=2*integer(tag)+1;denominator=1<<(len(tag)+1);lo=0;hi=1;den=1;out=[]
 for _ in range(n):
  span=hi-lo;scaled=numerator*den-lo*denominator
  target=scaled*ARITH_TOTAL//(span*denominator)
  a=next((a for a in range(27) if CUM[a]<=target<CUM[a+1]),None)
  if a is None:raise ValueError('ARITH_RANGE')
  out.append(a);lo,hi=lo*ARITH_TOTAL+span*CUM[a],lo*ARITH_TOTAL+span*CUM[a+1];den*=ARITH_TOTAL
 if arith_encode(out)!=ds:raise ValueError('NONCANONICAL_ARITH_TAG')
 return out

def spec(name):
 if name.startswith('HUFF_'):
  _,q,t=name.split('_');return dict(family='HUFF',q=int(q),tree=t)
 return dict(family='LZ' if name.startswith('LZ') else 'ARITH',q=2)
CODECS=['HUFF_2_ENGLISH','HUFF_2_UNIFORM','HUFF_5_ENGLISH','HUFF_5_UNIFORM','LZ78','LZW','LZ77','ARITH']

def compress(name,row):
 s=spec(name)
 if s['family']=='HUFF':return huff_encode(row,s['q'],s['tree'])
 return {'LZ78':lz78_encode,'LZW':lzw_encode,'LZ77':lz77_encode,'ARITH':arith_encode}[name](row)
def expand(name,ds):
 s=spec(name)
 if s['family']=='HUFF':return huff_decode(ds,s['q'],s['tree'])
 return {'LZ78':lz78_decode,'LZW':lzw_decode,'LZ77':lz77_decode,'ARITH':arith_decode}[name](ds)
def pack(ds,q):
 w=6 if q==2 else 3;ds=list(ds)+[1];ds += [0]*((-len(ds))%w);return [val(ds[i:i+w],q) for i in range(0,len(ds),w)]
def unpack(xs,q):
 w=6 if q==2 else 3
 if any(not 0<=x<q**w for x in xs):raise ValueError('PACK_RANGE')
 ds=[d for x in xs for d in digs(x,q,w)];z=0
 while ds and ds[-1]==0:ds.pop();z+=1
 if z>=w or not ds or ds.pop()!=1:raise ValueError('CANONICAL_SENTINEL_PADDING')
 return ds

def raw_encode(name,pt):return [pack(compress(name,row),spec(name)['q']) for row in pt]
def raw_decode(name,ct):return [expand(name,unpack(row,spec(name)['q'])) for row in ct]
def layer_encode(raw,layer,key):
 if any(not 0<=x<83 for x in flat(raw)):raise ValueError('QUINARY_PACK_OUTSIDE83')
 out=[]
 for row in raw:
  if layer=='SUB':rr=[key[x] for x in row]
  elif layer.startswith('ADD'):rr=[(x+key[i%len(key)])%83 for i,x in enumerate(row)]
  else:
   prev=0;rr=[]
   for x in row:rr.append((x-prev+key[0])%83);prev=x
  out.append(rr)
 return out

def layer_decode(ct,layer,key):
 out=[]
 inv={x:i for i,x in enumerate(key)} if layer=='SUB' else None
 for row in ct:
  if layer=='SUB':rr=[inv[x] for x in row]
  elif layer.startswith('ADD'):rr=[(x-key[i%len(key)])%83 for i,x in enumerate(row)]
  else:
   prev=0;rr=[]
   for c in row:prev=(prev+c-key[0])%83;rr.append(prev)
  out.append(rr)
 return out

def encode(name,pt,layer,key):return layer_encode(raw_encode(name,pt),layer,key)
def draw_key(layer,seed):
 r=random.Random(seed)
 if layer=='SUB':return r.sample(range(83),83)
 return [r.randrange(83) for _ in range(int(layer[-1]) if layer.startswith('ADD') else 1)]

@lru_cache(None)
def huff_dfa(name,A=27,domain=83):
 s=spec(name);q=s['q'];w=6 if q==2 else 3;codes=tree(q,s['tree'],A);prefix=sorted({c[:j] for c in codes.values() for j in range(len(c))},key=lambda z:(len(z),z));idx={p:i for i,p in enumerate(prefix)};leaves=set(codes.values());root=idx[()]
 def digit_step(state,d):
  nxt=set()
  for v in state:
   if v>=len(prefix):
    z=v-len(prefix)
    if d==0 and z<w-1:nxt.add(v+1)
   else:
    if v==root and d==1:nxt.add(len(prefix))
    p=prefix[v]+(d,)
    if p in leaves:nxt.add(root)
    elif p in idx:nxt.add(idx[p])
  return frozenset(nxt)
 states=[frozenset([root])];sid={states[0]:0};trans=[];accept=[];i=0
 while i<len(states):
  st=states[i];accept.append(any(v>=len(prefix) for v in st));row=[]
  for x in range(domain):
   z=st
   if x>=q**w:z=frozenset()
   else:
    for d in digs(x,q,w):z=digit_step(z,d)
   if z not in sid:sid[z]=len(states);states.append(z)
   row.append(sid[z])
  trans.append(row);i+=1
 return dict(transitions=trans,accept=accept,start=0,q=q,width=w,nfa_states=len(prefix)+w,states=len(states))

def dfa_accept(d,row):
 st=0
 for x in row:st=d['transitions'][st][x]
 return d['accept'][st]
def language_counts(d,n):
 edges=[collections.Counter(row) for row in d['transitions']];counts=[0]*len(edges);counts[0]=1;answers=[sum(c for c,a in zip(counts,d['accept']) if a)]
 for _ in range(n):
  nxt=[0]*len(edges)
  for i,c in enumerate(counts):
   if c:
    for j,m in edges[i].items():nxt[j]+=c*m
  counts=nxt;answers.append(sum(c for c,a in zip(counts,d['accept']) if a))
 return answers

def prefix_count(d,h,n):
 # Exact number of length-h prefixes extendible to a legal length-n body.
 good=list(d['accept']);edges=[collections.Counter(row) for row in d['transitions']]
 for _ in range(n-h):good=[any(good[j] for j in row) for row in d['transitions']]
 counts=[0]*len(edges);counts[0]=1
 for _ in range(h):
  nxt=[0]*len(edges)
  for i,c in enumerate(counts):
   if c:
    for j,m in edges[i].items():nxt[j]+=c*m
  counts=nxt
 return sum(c for c,a in zip(counts,good) if a)
