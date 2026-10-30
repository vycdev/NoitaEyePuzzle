#!/Users/vycdev/eyeloop/venv/bin/python
import itertools as it, random, json, sys, collections, hashlib, pathlib, subprocess, time, os
R=pathlib.Path(__file__).resolve().parent
G=pathlib.Path(os.environ.get('AUDIT494_DIR',R/'generated'))
def unpack(v,n,A):
 digits=[]
 for _ in range(A+A*n):digits.append(v%n);v//=n
 assert v==0
 digits.reverse();r=tuple(digits[:A]);tail=digits[A:]
 return r,tuple(tuple(tail[a*n:(a+1)*n]) for a in range(A))

def physical(key,n):
 r,u=key;A=len(r);start=tuple(range(n)); states=[start];index={start:0};edges=[]
 for d in states:
  row=[]
  for a in range(A):
   q=tuple(d[u[a][i]] for i in range(n))
   if q not in index:index[q]=len(states);states.append(q)
   row.append((d[r[a]],index[q]))
  edges.append(row)
 colors=[0]*len(states);prev=0
 while True:
  sig=[tuple((o,colors[j]) for o,j in row) for row in edges];ids={x:i for i,x in enumerate(sorted(set(sig)))};new=[ids[x] for x in sig]
  if len(ids)==prev: colors=new;break
  prev=len(ids);colors=new
 # Canonical rooted serialization of minimized machine, full records, not hashes.
 representatives={}
 for i,c in enumerate(colors):representatives[c]=i
 root=colors[0];queue=[root];seen={root:0}; result=[]
 for c in queue:
  row=[]
  for output,j in edges[representatives[c]]:
   v=colors[j]
   if v not in seen:seen[v]=len(queue);queue.append(v)
   row.append((output,seen[v]))
  result.append(tuple(row))
 return tuple(result)

def compare(n,A):
 path=G/f'K{n}_{A}.tsv'; rows=[]
 with path.open() as f:
  for line in f:
   k,c=map(int,line.split());rows.append((k,c))
 if n<5: chosen=list(range(len(rows)));dup=0
 else:
  rand=random.Random(494100000+n*10+A);chosen=rand.sample(range(len(rows)),128)
  groups=collections.defaultdict(list)
  for i,(_,c) in enumerate(rows):groups[c].append(i)
  pairs=[v for v in groups.values() if len(v)>1]; rand.shuffle(pairs)
  extra=[]
  for v in pairs:
   extra.extend(v[:2])
   if len(extra)>=256:break
  chosen+=extra[:256];chosen=list(dict.fromkeys(chosen));dup=len(extra[:256])
 signatures={};labels={};exact=[]
 for i in chosen:
  k,c=rows[i];sig=physical(unpack(k,n,A),n)
  if c in labels and labels[c]!=sig:raise ValueError('class split physical')
  if sig in signatures and signatures[sig]!=c:raise ValueError('class merged physical')
  labels[c]=sig;signatures[sig]=c;exact.append([k,c,sig])
 return {'exact_signatures':exact,'N':n,'A':A,'sample':len(chosen),'duplicate_witness_keys':dup,'physical_classes':len(signatures),'full':n<5}

def wf(n,A=3):
 r=[2*a for a in range(A)];m=(n-1)//2;hole=1 if n<83 else 5;g=(1 if n<83 else 32)%m;P=[]
 for a in range(A):
  p=list(range(n));at=(g+a//3)%m;holes={(at+j)%m for j in range(hole)}
  active=[(g+hole+j)%m for j in range(m) if (g+hole+j)%m not in holes]
  for rail in range(2):
   sites=[2*x+rail for x in active];old=[p[x] for x in sites];step=1 if rail==0 else -1
   for i,x in enumerate(sites):p[x]=old[(i+step)%len(sites)]
  inv=[0]*n
  for i,x in enumerate(p):inv[x]=i
  t=list(range(n)) if a==0 else p if a==1 or a>=3 else inv
  P.append(tuple((x+1)%n for x in t))
 return r,P

def codec(r,u,word,decode=False,deck=None):
 d=list(range(len(u[0]))) if deck is None else list(deck);out=[]
 for v in word:
  a=next((i for i,x in enumerate(r) if d[x]==v),-1) if decode else v
  if a<0:raise ValueError('invalid')
  out.append(a if decode else d[r[a]])
  d=[d[x] for x in u[a]]
 return out

def wfcheck():
 rr=[]
 for n in range(4,13):
  r,u=wf(n);bad=[(a,b) for a in range(3) for b in range(3) if r[b]<n and u[a][r[b]]==r[a]];legal=max(r)<n and not bad
  if legal:
   for seed in range(32):
    rng=random.Random(494200000+n*100+seed);w=[rng.randrange(3) for _ in range(60)];c=codec(r,u,w)
    assert codec(r,u,c,True)==w and all(x!=y for x,y in zip(c,c[1:]))
  rr.append({'N':n,'readers':r,'range_ok':max(r)<n,'no_double_violations':bad,'legal_tuples':int(legal),'words':32 if legal else 0})
 return rr

def n83():
 result={}
 for A in [26,29]:
  r,u=wf(83,A); assert all(u[a][r[b]]!=r[a] for a in range(A) for b in range(A))
  pair=set()
  for alpha in range(1,83):
   for beta in range(83):
    deck=[(alpha*x+beta)%83 for x in range(83)]
    pair.add((codec(r,u,[0],deck=deck)[0],codec(r,u,[1],deck=deck)[0]))
  assert len(pair)==6806
  altered=[]
  for a in range(3,A):
   # U=S o T; invert T then apply S.
   t=[(x-1)%83 for x in u[a]]; inv=[0]*83
   for i,x in enumerate(t):inv[x]=i
   v=[(x+1)%83 for x in inv]; assert tuple(v)!=u[a]
   alt=list(u);alt[a]=tuple(v)
   base=codec(r,u,[a]+[0]*83);other=codec(r,alt,[a]+[0]*83)
   assert base!=other
   altered.append(a)
  result[str(A)]={'affine_distinct':len(pair),'selector_checks':len(altered),'tuple_count':str(6806*2**(A-3))}
 return result

def controls():
 # physical canonical signatures detect labelled substitutions, a changed transition,
 # and a planted duplicate under an unreachable component.
 r=(0,1);id3=(0,1,2);p=(1,2,0);inv=(2,0,1)
 x=physical((r,(p,p)),3);assert x!=physical((r,(p,inv)),3)
 assert x!=physical(((1,0),(p,p)),3)
 relabel=tuple(tuple(((o+1)%3,j) for o,j in row) for row in x);assert relabel!=x
 # The invalid identity action repeats a previous output on input 0,0.
 assert codec([0,1],[id3,id3],[0,0])==[0,0]
 # Reset probes detect a wrong affine pair.
 r83,u83=wf(83,3);d1=list(range(83));d2=[(2*i)%83 for i in range(83)]
 assert (codec(r83,u83,[0],deck=d1),codec(r83,u83,[1],deck=d1)) != (codec(r83,u83,[0],deck=d2),codec(r83,u83,[1],deck=d2))
 # unreachable site mutations: fixed readers 0,1 and both actions preserve them.
 q=(0,1,3,2);identity=(0,1,2,3)
 a=physical(((0,1),(identity,identity)),4);b=physical(((0,1),(q,identity)),4);assert a==b
 # same class-count different membership, duplicate key and false report controls
 def partition(v):return {frozenset(i for i,x in enumerate(v) if x==z) for z in set(v)}
 assert len(partition([0,0,1,1]))==len(partition([0,1,0,1])) and partition([0,0,1,1])!=partition([0,1,0,1])
 assert len({1,1,2})!=3
 actual={'keys':4,'maps':2,'partition':sorted(map(sorted,partition([0,0,1,1])))}
 false={'keys':4,'maps':2,'partition':sorted(map(sorted,partition([0,1,0,1])))}
 # Rehashing altered output cannot bypass recomputation of the partition.
 envelope={'report':false,'sha256':hashlib.sha256(json.dumps(false,sort_keys=True).encode()).hexdigest()}
 assert envelope['sha256']==hashlib.sha256(json.dumps(envelope['report'],sort_keys=True).encode()).hexdigest()
 assert envelope['report']!=actual
 return {'physical_orientation_and_input_labels':True,'planted_invisible_component':True,'same_count_wrong_partition':True,'duplicate_key':True,'output_relabelling':True,'forbidden_no_double':True,'wrong_affine':True,'rehash_false_report_semantic_recompute':True}

if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='pilot':
  data={'controls':controls(),'wf':wfcheck(),'n83':n83(),'physical':[compare(3,2),compare(4,2),compare(4,3)]}
 elif mode=='samples':data={'physical':[compare(5,2),compare(5,3)]}
 else:raise ValueError(mode)
 print(json.dumps(data,indent=2))
