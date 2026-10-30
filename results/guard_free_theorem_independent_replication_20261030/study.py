import itertools as it, json, random, math, time, sys
from pathlib import Path
P=Path(__file__).parent
O=P/'generated'; O.mkdir(exist_ok=True)
def dump(path,obj): path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def matchings(xs):
 if len(xs)<2: yield []; return
 if len(xs)%2:
  for k in xs:
   for z in matchings([x for x in xs if x!=k]): yield z
 else:
  a=xs[0]
  for b in xs[1:]:
   for z in matchings([x for x in xs[1:] if x!=b]): yield [(a,b)]+z
def perm(n,edges):
 t=list(range(n))
 for a,b in edges: t[a],t[b]=t[b],t[a]
 return t
def bank(n): return list(range(0,2*(n//2),2))
def robust(n,t):
 x=set(bank(n)); return not any((t[i]+1)%n in x for i in x)
def physical(n,t):
 # Follow every labelled card from its old read site to its next physical location.
 x=bank(n); deck=list(range(n)); new=[deck[(t[i]+1)%n] for i in range(n)]
 return all(deck[a]!=new[b] for a in x for b in x)
def countmatch(n): return math.factorial(n)//(math.factorial(n%2)*2**(n//2)*math.factorial(n//2))
def census(n):
 x=set(bank(n)); port=n-2; rows=[]; c={'total':0,'rail':0,'bridge':0,'unsafe':0}
 for es in matchings(list(range(n))):
  t=perm(n,es); a=robust(n,t); b=physical(n,t); assert a==b
  cross=[(i,j) for i,j in es if (i in x)!=(j in x)]
  cls='rail' if not cross else 'bridge' if len(cross)==1 and port in cross[0] else 'unsafe'
  assert a==(cls!='unsafe'); c[cls]+=1;c['total']+=1
  rows.append({'t':t,'class':cls})
 m=n//2; assert c['rail']==countmatch(m)*countmatch(m+1)
 assert c['bridge']==m*countmatch(m-1)*countmatch(m)
 assert c['total']==countmatch(n)
 dump(O/f'matching{n}.json',rows); return c

def tape(n,f,seed):
 r=random.Random(seed); m=n//2; X=bank(n); Y=[i for i in range(n) if i not in X]
 def rndmatch(a):
  a=a[:];r.shuffle(a);return list(zip(a[::2],a[1::2]))
 base=[rndmatch(X),rndmatch(Y)];out=[]
 for letter in range(2):
  if f=='SND': es=rndmatch(X)+rndmatch(Y)
  elif f=='BRIDGE' and n%2:
   p=n-2;x=r.choice(X);es=[(x,p)]+rndmatch([i for i in X if i!=x])+rndmatch([i for i in Y if i!=p])
  elif f=='BRIDGE': es=rndmatch(X)+rndmatch(Y)
  elif f=='WEAVE':
   es=[]
   for rail in base:
    a=rail[:]; order=list(range(len(a)));r.shuffle(order)
    for j in range(min(8,len(a)//2)):
     u,v=order[2*j:2*j+2];(a1,b1),(c1,d1)=a[u],a[v]
     if r.randrange(2): c1,d1=d1,c1
     a[u]=(a1,c1);a[v]=(b1,d1)
    es+=a
  else:
   pairs=rndmatch(list(range(m)));es=[p for a,b in pairs for p in [(X[a],X[b]),(Y[a],Y[b])]]
   used=set(sum(([a,b] for a,b in es),[])); remaining=[y for y in Y if y not in used]
   if len(remaining)==2: es.append(tuple(remaining))
  t=perm(n,es); assert len(es)==m and len(set(sum(([a,b] for a,b in es),[])))==2*m and robust(n,t) and physical(n,t)
  out.append(t)
 return out

def step(deck,q,a,tapes):
 n=len(deck);m=n//2;site=2*((a+sum(v+1 for v in q if v!=-1))%m); val=deck[site]
 b=q[0] if q else a; t=tapes[b] if b!=-1 else list(range(n))
 nd=[deck[(t[i]+1)%n] for i in range(n)]
 return nd,(q[1:]+(a,)) if q else (),val

def replay(n,d,tapes,q,word,deck=None):
 deck=list(range(n)) if deck is None else list(deck); outputs=[]
 for a in word: deck,q,v=step(deck,q,a,tapes);outputs.append(v)
 return deck,q,outputs

def paths(n,d,tapes,mode):
 contexts=list(it.product((-1,0,1),repeat=d))
 prefixes=[p for l in range(3) for p in it.product((0,1),repeat=l)]
 if mode=='A': pairs=[(list(range(n)),q,list(range(n)),h) for q in contexts for h in contexts]; lengths=[d+3]
 else:
  states=[replay(n,d,tapes,(-1,)*d,p)[:2] for p in prefixes]
  pairs=[(a,q,b,h) for a,q in states for b,h in states];lengths=range(9)
 counts={'paths':0,'ticks':0,'bank_entries':0,'presettle_ticks':0,'presettle_selected_equal':0,'violations':0,'first_applicable_index':d}
 for da,qa,db,qb in pairs:
  for l in lengths:
   for word in it.product((0,1),repeat=l):
    if l<d+1: continue
    a=da[:];b=db[:];q=qa;h=qb; sigma=None
    for i,c in enumerate(word):
     if i==d:
      inv=[0]*n
      for j,v in enumerate(a):inv[v]=j
      sigma=[b[inv[v]] for v in range(n)]
     if i>=d:
      counts['ticks']+=1
      for j in bank(n):
       counts['bank_entries']+=1
       if sigma[a[j]]!=b[j]:counts['violations']+=1
     na,nq,va=step(a,q,c,tapes);nb,nh,vb=step(b,h,c,tapes)
     if i<d:counts['presettle_ticks']+=1; counts['presettle_selected_equal']+=int(va==vb)
     else: assert sigma[va]==vb
     a,q,b,h=na,nq,nb,nh
    counts['paths']+=1
 return counts

def main():
 t=time.monotonic();mode=sys.argv[1]
 if mode=='match':
  out={str(n):census(n) for n in (5,7,9,11)};dump(P/'MATCHING.json',out);print(out)
 elif mode=='tapes':
  all={}
  for n in (7,8,9):
   for fi,f in enumerate(('SND','WEAVE','BRIDGE','LIFT')):
    seed=618000+n*10+fi;all[f'{n}/{f}']={'seed':seed,'bank':bank(n),'tapes':tape(n,f,seed)}
  dump(P/'TAPES.json',all)
 elif mode=='paths':
  tapes=json.loads((P/'TAPES.json').read_text());out={}
  for key,rec in tapes.items():
   n=int(key.split('/')[0])
   for d in (0,2,3):
    out[f'{key}/{d}']={p:paths(n,d,rec['tapes'],p) for p in ('A','B')}
    print(key,d,flush=True)
  dump(P/'COVARIANCE.json',out)
 print('seconds',time.monotonic()-t)
if __name__=='__main__':main()
