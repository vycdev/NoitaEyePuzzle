"""Three non-deck puzzle models with complete, exact unknown-key legality.

A27 means ranks0..26. Glyph numbers retain their stated base5 encoding.
The permutation model transposes the whole concatenated digit packet, not
characters and not an alphabet naming. The two pads contain genuinely paid
independent material at every packet position; no PRNG seed expansion.
"""
from fd1145_common import *
MODELS=['DIGIT_TRANS','OTP83','DIGIT_ADD']
def digits(g):return [g//25,g//5%5,g%5]
def value(ds):return 25*ds[0]+5*ds[1]+ds[2]
def flatten(rows):return sum(rows,[])
def reshape(xs,lengths):
 out=[];p=0
 for n in lengths:out.append(xs[p:p+n]);p+=n
 assert p==len(xs);return out

def encrypt(model,key,pt):
 xs=flatten(pt);shape=list(map(len,pt))
 if model=='OTP83':
  assert len(key)==len(xs) and all(0<=k<83 for k in key)
  ys=[(a+k)%83 for a,k in zip(xs,key)]
 elif model=='DIGIT_ADD':
  ds=sum(map(digits,xs),[]);assert len(key)==len(ds) and all(0<=k<5 for k in key)
  out=[(a+k)%5 for a,k in zip(ds,key)];ys=[value(out[t:t+3]) for t in range(0,len(out),3)]
 else:
  assert model=='DIGIT_TRANS';ds=sum(map(digits,xs),[]);assert sorted(key)==list(range(len(ds)))
  out=[ds[i] for i in key];ys=[value(out[t:t+3]) for t in range(0,len(out),3)]
 return reshape(ys,shape)

def key_for(model,pt,ct):
 a=flatten(pt);c=flatten(ct);assert len(a)==len(c)
 if model=='OTP83':return [(y-x)%83 for x,y in zip(a,c)]
 ad=sum(map(digits,a),[]);cd=sum(map(digits,c),[])
 if model=='DIGIT_ADD':return [(y-x)%5 for x,y in zip(ad,cd)]
 queues={d:collections.deque(i for i,x in enumerate(ad) if x==d) for d in range(5)}
 assert collections.Counter(ad)==collections.Counter(cd)
 return [queues[d].popleft() for d in cd]

def solve(model,ct):
 shape=list(map(len,ct));xs=flatten(ct);N=len(xs);assert all(type(g)is int and 0<=g<83 for g in xs)
 if model=='DIGIT_TRANS':
  ds=sum(map(digits,xs),[]);z=ds.count(0)
  # Every rank0..26 contains a zero. Conversely reserve N zeros as high
  # digits; pair every remaining digit to form ranks0..24. This is exact.
  if z<N:return dict(status='UNSAT',N=N,zero_digits=z,required=N,proof='Every A27 input trigram has at least one0; digit transposition preserves counts.')
  rest=ds.copy()
  for _ in range(N):rest.remove(0)
  a=[5*rest[2*t]+rest[2*t+1] for t in range(N)];pt=reshape(a,shape)
 else:pt=reshape([0]*N,shape)
 key=key_for(model,pt,ct);assert encrypt(model,key,pt)==ct
 # All A27 texts are possible under either independent pad. For a digit
 # transposition every order of a feasible multiset is possible. No language
 # prior, equivalence projection or supplied answer enters the selection.
 return dict(status='SAT',plaintext=pt,key=key,unique_plaintext=False,selection='Constructive legality witness only; zero ranks for pads, stable digit repacking for transposition.',zero_digits=sum(d==0 for g in xs for d in digits(g)),N=N)

def literal(model,key,pt):
 # Separate forward list/table operations, no encrypt/key_for/digits call.
 source=[]
 for row in pt:
  for a in row:source.extend([(a//25)%5,(a//5)%5,a%5])
 if model=='DIGIT_TRANS':
  assert len(set(key))==len(source) and min(key,default=0)>=0 and max(key,default=-1)<len(source)
  stream=[source[j] for j in key]
 elif model=='DIGIT_ADD':
  addition=[[((a+b)%5) for b in range(5)] for a in range(5)];stream=[addition[a][b] for a,b in zip(source,key)]
 else:
  wheel=list(range(83));out=[];p=0
  for row in pt:
   rr=[]
   for a in row:
    k=key[p];p+=1;turned=wheel[k:]+wheel[:k];rr.append(turned[a])
   out.append(rr)
  return out
 xs=[int(''.join(map(str,stream[p:p+3])),5) for p in range(0,len(stream),3)]
 out=[];p=0
 for row in pt:out.append(xs[p:p+len(row)]);p+=len(row)
 return out

def main():
 if sys.argv[1]=='solve':
  model,ip,op=sys.argv[2:];write(op,solve(model,read(ip)['ciphertext']))
if __name__=='__main__':main()
