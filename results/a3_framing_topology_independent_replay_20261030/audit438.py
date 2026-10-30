import itertools, json, hashlib, random, time, sys, os, math
from pathlib import Path
P=Path(__file__).resolve().parent
SRC=Path(os.environ.get('FRAMING_INPUT', '/Users/vycdev/code/NoitaEyePuzzle-lane3/results/k0_unicity_distance_20261030/SCIENTIFIC_INPUTS.json'))
data=json.loads(SRC.read_text())['published_framing']; lengths=data['lengths']; pairs=data['pairwise_opening_lengths_upper_triangle']
M=[[0]*9 for _ in range(9)]; k=0
for i in range(9):
 for j in range(i+1,9): M[i][j]=M[j][i]=pairs[k]; k+=1
# Internal nodes arise from equivalence classes at each observed LCP, independent of reported fork list.
def build(ids, depth=0):
 if len(ids)==1: return {'leaf':ids[0], 'depth':(lengths[ids[0]]+3)//4}
 d=min(M[i][j] for i in ids for j in ids if i<j); groups=[]; unseen=set(ids)
 while unseen:
  i=min(unseen); group=sorted(j for j in unseen if j==i or M[i][j]>d); unseen.difference_update(group); groups.append(group)
 assert len(groups)>1
 return {'depth':(d+3)//4,'children':[build(g,d) for g in groups]}
T=build(list(range(9)))
def forks(t):
 if 'leaf' in t:return []
 return [t]+sum((forks(x) for x in t['children']),[])
F=forks(T); assert sorted((x['depth'],len(x['children'])) for x in F)==[(1,2),(2,3),(3,2),(5,3),(6,3)]
assert all(x['depth']<y['depth'] for x in F for y in x['children'])
def lcp(a,b):
 return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def target(t):
 def leaves(n): return [n['leaf']] if 'leaf' in n else sum((leaves(c) for c in n['children']),[])
 count=max(leaves(t))+1; lens=[0]*count; mat=[[0]*count for _ in range(count)]
 def walk(n):
  if 'leaf' in n: lens[n['leaf']]=n['depth']; return [n['leaf']]
  groups=[walk(c) for c in n['children']]
  for i,g in enumerate(groups):
   for h in groups[i+1:]:
    for a in g:
     for b in h: mat[a][b]=mat[b][a]=n['depth']
  return sum(groups,[])
 walk(t); return lens,mat
def edgecount(t):
 def rec(n,prev): return n['depth']-prev+(sum(rec(c,n['depth']) for c in n['children']) if 'children' in n else 0)
 return rec(t,0)
def refine(n,shift=0):
 if 'leaf' in n:return {'leaf':n['leaf'],'depth':n['depth']+shift}
 d=n['depth']+shift; c=n['children']
 if len(c)==3:return {'depth':d,'children':[refine(c[0],shift),{'depth':d+1,'children':[refine(c[1],shift+1),refine(c[2],shift+1)]}]}
 return {'depth':d,'children':[refine(x,shift) for x in c]}
B=refine(T)
def assignments(A):
 for vals in itertools.product(range(A), repeat=sum(len(f['children']) for f in F)):
  pos=0; ok=True
  for f in F:
   n=len(f['children']); chunk=vals[pos:pos+n]; distinct=len(set(chunk))==n
   distinct2=all(chunk[i]!=chunk[j] for i in range(n) for j in range(i+1,n)); assert distinct == distinct2
   ok &= distinct; pos+=n
  if ok: yield vals
def action_bank(N,A):
 bank=[]
 for a in range(A):
  options=[]
  for p in itertools.permutations(range(N)):
   inv=sum(p[i]>p[j] for i in range(N) for j in range(i+1,N))
   if inv%2==0 and all(p[b]!=a for b in range(A)):options.append(p)
  assert options; bank.append(options)
 return bank
def tape(p, size):
 cur=list(range(len(p))); swaps=[]
 for i in range(len(p)):
  if cur[i]!=p[i]:
   j=cur.index(p[i]);cur[i],cur[j]=cur[j],cur[i];swaps.append((i,j))
 assert len(swaps)%2==0 and len(swaps)<=size
 swaps += [(0,1),(0,1)]*((size-len(swaps))//2)
 test=list(range(len(p)))
 for i,j in swaps:test[i],test[j]=test[j],test[i]
 assert tuple(test)==p and len(swaps)==size
 return swaps
def words(tree,A,labels=None,rng=None):
 fs=forks(tree); mapping={}; off=0
 for f in fs:
  n=len(f['children']); v=labels[off:off+n] if labels is not None else rng.sample(range(A),n);mapping[id(f)]=v;off+=n
 out=[None]*len(target(tree)[0])
 def go(n,prefix):
  p=list(prefix)
  while len(p)<n['depth']:p.append(rng.randrange(A) if rng else 0)
  if 'leaf' in n:out[n['leaf']]=p;return
  for c,a in zip(n['children'],mapping[id(n)]):go(c,p+[a])
 go(tree,[]);return out
def encode(w,N,acts):
 deck=list(range(N));out=[]
 for a in w:
  out.append(deck[a]); new=[0]*N
  for site in range(N):new[site]=deck[acts[a][site]]
  deck=new
 return out
def decode(c,N,acts):
 # face-to-site representation; next site is action of prior site
 loc=list(range(N));out=[]
 for face in c:
  site=loc[face]; assert site<len(acts);out.append(site)
  inv=[acts[site].index(x) for x in range(N)]
  loc=[inv[x] for x in loc]
 return out
def verify(ws,tree,N,acts):
 lens,mat=target(tree); assert list(map(len,ws))==lens
 cs=[encode(w,N,acts) for w in ws]
 assert all(decode(c,N,acts)==w for c,w in zip(cs,ws))
 assert all(all(x!=y for x,y in zip(c,c[1:])) for c in cs)
 assert all(lcp(ws[i],ws[j])==mat[i][j]==lcp(cs[i],cs[j]) for i in range(len(ws)) for j in range(i+1,len(ws)))
 return cs
def digest(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def finalizer(count,expected,disagree=False,capped=False):
 if disagree:return 'DISAGREEMENT'
 if capped:return 'CAP'
 return 'COMPLETE' if count==expected else 'INCOMPLETE'
def run(out, pilot=False, seed_base=438100000):
 out.mkdir(parents=True,exist_ok=False); start=time.monotonic()
 banks={(N,A):action_bank(N,A) for N in (4,5) for A in (2,3)}
 witnesses={str(N):[list(x[0]) for x in banks[N,3]] for N in (4,5)}
 tapes={str(N):{str(size):[tape(x[0],size) for x in banks[N,3]] for size in (4,8)} for N in (4,5)}
 counts={}; legal=[]
 for A in (2,3):
  for x in assignments(A):
   if A==3:
    if not pilot or len(legal)<256:legal.append(x)
    if pilot and len(legal)==256:break
  counts[str(A)]=0 if A==2 else len(legal)
 for x in legal:
  w=words(T,3,x)
  for N in (4,5):verify(w,T,N,[v[0] for v in banks[N,3]])
 plants={}; total=4 if pilot else 32
 for N in (4,5):
  rng=random.Random(seed_base+N)
  for kind,tree,A in [('original',T,3),('binary',B,2)]:
   for i in range(total):
    acts=[rng.choice(v) for v in banks[N,A]]; w=words(tree,A,rng=rng);c=verify(w,tree,N,acts)
    plants[f'{N}/{kind}/{i}']=digest([acts,w,c])
 result={'tree':T,'binary_tree':B,'original_lengths':target(T)[0],'original_matrix':target(T)[1], 'original_edges':edgecount(T),'binary_lengths':target(B)[0],'binary_matrix':target(B)[1],'binary_edges':edgecount(B),'counts':counts,'checked_assignments':{'2':8192,'3':1594323 if not pilot else 'prefix through 256 legal'},'analytic':{'2':0,'3':math.perm(3,2)**2*math.perm(3,3)**3},'physical_per_N':len(legal),'random_per_cell':total,'plant_hashes':plants,'witnesses':witnesses,'tapes':tapes}
 (out/'scientific.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 return result,time.monotonic()-start
if __name__=='__main__':
 mode=sys.argv[1]; out=Path(sys.argv[2]); r,secs=run(out,mode=='pilot',438200000 if mode=='pilot' else 438100000); print(json.dumps({'seconds':secs,'hash':digest(r),'counts':r['counts']}))
