"""Step142 synthetic TC support model; no external/research inputs imported."""
import hashlib,itertools,json,math,random,time,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent
NS=142000000
LENGTHS=[98,102,117,101,136,123,118,119,113]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
ORIGINAL_FORKS=[(2,list(range(9)),[[0,1,2],[3,4,5,6,7,8]]),(5,[3,4,5,6,7,8],[[3],[4,6,7,8],[5]]),(9,[4,6,7,8],[[4],[6,7,8]]),(20,[6,7,8],[[6],[7],[8]]),(24,[0,1,2],[[0],[1],[2]])]
C=.015673386

def rng(*tags):return random.Random(int.from_bytes(hashlib.sha256(json.dumps([NS,*tags],separators=(',',':')).encode()).digest()[:8],'little'))
def sha(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,v):ROOT.joinpath(name).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc)
 elapsed=(now-datetime.datetime(2026,10,29,14,21,59,tzinfo=datetime.timezone.utc)).total_seconds()
 with ROOT.joinpath('CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'monotonic':time.monotonic(),'conservative_awake_seconds':elapsed})+'\n')
 if elapsed>12600:raise RuntimeError('hard awake limit')
 return elapsed

def params(n,a=None):
 a=a or max(3,round(27*n/83));f=n//2
 # Preserve strict nesting when proportional fork times would collide.
 ft={};last=0
 for t,_,_ in ORIGINAL_FORKS:
  z=max(last+1,round(t*n/83));ft[t]=z;last=z
 lens=[max(ft[24]+8,round(x*n/83)) for x in LENGTHS]
 return {'n':n,'a':a,'f':f,'m':max(1,round(16*n/83)),'c':C,'lengths':lens,'prefix':[ft[x] for x in PREFIX],
 'forks':[(ft[t],g,ch) for t,g,ch in ORIGINAL_FORKS], 'block_length':max(1,round(3*n/83)),
 'motif_min':max(2,round(24*n/83)),'motif_max':max(2,round(30*n/83)),
 'motif_offsets':[max(1,round(30*n/83)),max(1,round(35*n/83))]}

def make_key(p,r):
 n,a,f,m=p['n'],p['a'],p['f'],p['m'];sites=list(range(n));read=r.sample(sites,a)
 F=read+r.sample([x for x in sites if x not in read],f-a);F=set(F);G=set(sites)-F
 S=list(range(n))
 for group in [sorted(F),sorted(G)]:
  v=r.sample(group,len(group))
  for x,y in zip(group,v):S[x]=y
 xf=r.sample(sorted(F),len(F));xn=r.sample(sorted(G),len(G));cross=[]
 for x,y in zip(xf,xn):
  if r.random()<C:S[x],S[y]=S[y],S[x];cross.append([x,y])
 actions=[];pairs=[]
 for letter in range(a):
  for attempt in range(100000):
   T=list(range(n));ps=[]
   for _ in range(m):
    x=r.randrange(n);crossing=r.random()<C;region=(G if x in F else F) if crossing else (F if x in F else G)
    choices=sorted(region-{x});y=r.choice(choices);T[x],T[y]=T[y],T[x];ps.append([x,y])
   U=[S[x] for x in T]
   if read[letter] not in [U[x] for x in read]:break
  else:raise RuntimeError('key rejection cap')
  actions.append(U);pairs.append(ps)
 # Gauge D=identity by labelling sites with initial ciphertext labels.
 D=r.sample(sites,n);inv=[D.index(x) for x in sites]
 key={'n':n,'a':a,'m':m,'deck':sites,'read':[D[x] for x in read],
      'S':[D[S[inv[x]]] for x in sites], 'actions':[[D[U[inv[x]]] for x in sites] for U in actions],
      'F':sorted(D[x] for x in F),'pairs':[[[D[x],D[y]] for x,y in ps] for ps in pairs]}
 return key

def canonical(k,pt=None):
 order=sorted(range(k['a']),key=lambda a:k['read'][a]);inverse={a:i for i,a in enumerate(order)}
 kk={**k,'read':[k['read'][a] for a in order],'actions':[k['actions'][a] for a in order]}
 if 'pairs' in k:kk['pairs']=[k['pairs'][a] for a in order]
 return (kk,[[inverse[a] for a in row] for row in pt]) if pt is not None else kk

def encode(k,pt):
 out=[]
 for row in pt:
  D=k.get('deck',list(range(k['n']))).copy();ct=[]
  for a in row:
   ct.append(D[k['read'][a]]);D=[D[x] for x in k['actions'][a]]
  out.append(ct)
 return out

def decode(k,ct):
 out=[]
 for row in ct:
  D=k.get('deck',list(range(k['n']))).copy();pt=[]
  for c in row:
   bank=[D[x] for x in k['read']]
   if c not in bank:return None
   a=bank.index(c);pt.append(a);D=[D[x] for x in k['actions'][a]]
  out.append(pt)
 return out

def lcp(x,y):return next((t for t,(a,b) in enumerate(zip(x,y)) if a!=b),min(len(x),len(y)))
def tree(pt):return [lcp(pt[i],pt[j]) for i in range(len(pt)) for j in range(i+1,len(pt))]
def observations(ct):return [[int(ct[i][t]==ct[j][t]) for t in range(min(len(ct[i]),len(ct[j])))] for i in range(len(ct)) for j in range(i+1,len(ct))]

def source(p,r,with_blocks=True):
 a=p['a'];nmax=max(p['lengths']);base=[r.randrange(a) for _ in range(nmax)];opens=[max(p['prefix'][sum(8-k for k in range(min(i,j)))+abs(j-i)-1] for j in range(9) if i!=j) for i in range(9)]
 # Full-support abstraction of post-opening 12% substitutions. Use the actual
 # Bernoulli probability for generation; it imposes no hard upper edit budget.
 q=[base[:n] for n in p['lengths']]
 for t,g,ch in p['forks']:
  letters=r.sample(range(a),len(ch))
  for h,v in zip(ch,letters):
   for i in h:q[i][t]=v
 for i in range(9):
  for t in range(opens[i]+1,len(q[i])):
   if r.random()<.12:
    v=r.randrange(a-1);q[i][t]=v+(v>=q[i][t])
 M=r.randint(p['motif_min'],p['motif_max']);motif=[r.randrange(a) for _ in range(M)];copies=[]
 for i,off in zip([1,2],p['motif_offsets']):
  lo=opens[i]+1;hi=len(q[i])-M-off
  if hi<lo:raise RuntimeError('reduced motif geometry')
  at=r.randint(lo,hi)
  for start in [at,at+off]:q[i][start:start+M]=motif;copies.append([i,start])
 pt=[row.copy() for row in q];edits=[]
 if with_blocks:
  for t,g,ch in p['forks']:
   child=r.randrange(len(ch));tokens=[r.randrange(a) for _ in range(p['block_length'])]
   for i in ch[child]:pt[i][t+1:t+1+len(tokens)]=tokens
   edits.append({'fork':t,'child':child,'tokens':tokens})
 if tree(pt)!=p['prefix']:return None
 return {'pt':pt,'preblock':q,'motif':motif,'copies':copies,'edits':edits}

def plant(p,tag,with_blocks=True):
 r=rng('plant',tag);key=make_key(p,r)
 for attempt in range(10000):
  s=source(p,r,with_blocks)
  if s is not None:break
 else:raise RuntimeError('source rejection cap')
 key,pt=canonical(key,s['pt']);ct=encode(key,pt)
 assert decode(key,ct)==pt and tree(ct)==p['prefix']
 return {'id':str(tag),'params':p,'ciphertext':ct,'returns':observations(ct)}, {'key':key,'plaintext':pt,'source':s,'attempts':attempt+1}

def structure(k):return {'read':k['read'],'actions':k['actions']}
def class_count(p):return math.comb(p['n']-p['a'],p['f']-p['a'])
def transposition_domain(n,m):
 # Exact distinct permutations expressible by m transpositions: Cayley distance
 # <=m and parity m. Not a uniform TC generator probability.
 row=[1]
 for j in range(1,n+1):row=[0]+[(row[k-1] if k-1<len(row) else 0)+(j-1)*(row[k] if k<len(row) else 0) for k in range(1,j+1)]
 return sum(row[n-d] for d in range(m+1) if (m-d)%2==0)

def class_certificate(k,F):
 """Any partition containing reads has positive TC support at 0<c<1.
 Undo S crossing domains in pairs. Undoing swaps leaves a class-preserving S0;
 every given T factor pair is a legal within/cross choice of positive weight.
 """
 n=k['n'];F=set(F);G=set(range(n))-F
 if len(F)!=n//2 or not set(k['read'])<=F:return None
 S=k['S'];outF=[x for x in sorted(F) if S[x] in G];outG=[x for x in sorted(G) if S[x] in F]
 assert len(outF)==len(outG)
 S0=S.copy();cross=list(zip(outF,outG))
 for x,y in cross:S0[x],S0[y]=S0[y],S0[x]
 assert all((x in F)==(S0[x] in F) for x in range(n))
 reconstructed=S0.copy()
 for x,y in cross:reconstructed[x],reconstructed[y]=reconstructed[y],reconstructed[x]
 assert reconstructed==S
 for a,ps in enumerate(k['pairs']):
  T=list(range(n))
  for x,y in ps:T[x],T[y]=T[y],T[x]
  assert [S[x] for x in T]==k['actions'][a]
 return {'F':sorted(F),'base_shuffle':S0,'cross_pairs':cross,'positive_probability':True}
