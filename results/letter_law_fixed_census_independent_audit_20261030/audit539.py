#!/usr/bin/env python3
"""Independent preflight: exact ordered injections and physical tree vs N² moments."""
import itertools, math, json, hashlib, pathlib, re, datetime
from fractions import Fraction as F
from collections import defaultdict
ROOT=pathlib.Path(__file__).resolve().parent
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/natural_duration_letter_law_isolation_20261030')
K=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/rising_hazard_theory_20261030')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def elementary(v,k):
 d=[F(1)]+[F(0)]*k
 for x in v:
  for j in range(k,0,-1): d[j]+=x*d[j-1]
 return d[k]
def marginal(p,g):
 z=elementary(p,g); a=len(p)
 one=[p[i]*elementary(p[:i]+p[i+1:],g-1)/(g*z) for i in range(a)]
 two=[[F(0) for _ in p] for _ in p]
 if g>1:
  for i in range(a):
   for j in range(a):
    if i!=j: two[i][j]=p[i]*p[j]*elementary([p[k] for k in range(a) if k not in (i,j)],g-2)/(g*(g-1)*z)
 return one,two
def law(p,g,different):
 one,two=marginal(p,g)
 return {(i,j): (two[i][j] if different else one[i] if i==j else F(0)) for i in range(len(p)) for j in range(len(p))}
def evolve(deck,u): return tuple(deck[i] for i in u)
def tree(p,plan,actions,read):
 n=len(actions[0]); state={(tuple(range(n)),tuple(range(n)),False):F(1)}; out=[]
 for g,diff in plan:
  new=defaultdict(F); hit=F(0); risk=F(0); first=F(0)
  for (d,e,dead),mass in state.items():
   for (a,b),w in law(p,g,diff).items():
    if not w: continue
    eq=d[read[a]]==e[read[b]]; hit+=mass*w*eq
    if not dead: risk+=mass*w;first+=mass*w*eq
    new[evolve(d,actions[a]),evolve(e,actions[b]),dead or eq]+=mass*w
  out.append((hit,risk,first));state=new
 return out
def moments(p,plan,actions,read):
 n=len(actions[0]); h=[[F(i==j) for j in range(n)] for i in range(n)]; out=[]
 for g,diff in plan:
  q=law(p,g,diff)
  out.append(sum(w*h[read[a]][read[b]] for (a,b),w in q.items()))
  h=[[sum(w*h[actions[a][i]][actions[b][j]] for (a,b),w in q.items()) for j in range(n)] for i in range(n)]
 return out
def controls():
 tested=0
 for weights in ([1,1,1],[1,2,4],[2,3,5,7]):
  p=[F(x,sum(weights)) for x in weights]; A=len(p)
  for g in range(1,A+1):
   tuples=list(itertools.permutations(range(A),g)); w=[math.prod((p[i] for i in t),start=F(1)) for t in tuples]; z=sum(w); one,two=marginal(p,g)
   assert z==math.factorial(g)*elementary(p,g)
   assert all(sum(x for t,x in zip(tuples,w) if t[0]==i)/z==one[i] for i in range(A))
   if g>1: assert all(sum(x for t,x in zip(tuples,w) if t[0]==i and t[1]==j)/z==two[i][j] for i in range(A) for j in range(A))
   if len(set(weights))==1:
    assert all(x==F(1,A) for x in one)
    if g>1: assert all(two[i][j]==(F(0) if i==j else F(1,A*(A-1))) for i in range(A) for j in range(A))
   tested+=len(tuples)
 # Distinct and shared pair laws, changing g; overlapping intervals represented by their union.
 acts=[(1,2,0),(2,0,1),(0,2,1)];read=[0,1,2]
 plans=[[(2,True),(3,True),(3,True),(2,False),(2,False)],[(2,True),(2,False),(2,True),(3,True),(3,False)]]
 trees=0
 for weights in ([1,1,1],[1,2,4]):
  p=[F(x,sum(weights)) for x in weights]
  for plan in plans:
   t=tree(p,plan,acts,read);m=moments(p,plan,acts,read)
   assert [x[0] for x in t]==m
   assert t[0][0]==0 and t[0][1]==1 and t[0][2]==0
   trees+=1
 return {'tuple_cases':tested,'physical_trees':trees,'status':'PASS','caveat':'Small exact controls only; not the required full adapter and inference control suite.'}
def pin_and_count():
 inp=json.loads((P/'INPUTS.json').read_text());freeze=json.loads((P/'FREEZE.json').read_text());pins={}
 for f in ['FREEZE.json','INPUTS.json','GENERATED_MANIFEST.json']:
  pins[f]=sha(P/f)
 assert pins['INPUTS.json']==freeze['pins']['INPUTS.json']
 for f in ['KEYS.json','NATURAL_K.json']:
  pins['490/'+f]=sha(K/f); assert pins['490/'+f]==freeze['inherited'][f]
 counts=[]; vectors={}
 for b in inp['books']:
  path=pathlib.Path(b['pin']['path']);raw=path.read_bytes();assert len(raw)==b['pin']['bytes'] and hashlib.sha256(raw).hexdigest()==b['pin']['sha256']
  text=raw.decode('utf8');m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',text,re.I)
  if m:text=text[m.end():]
  m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',text,re.I)
  if m:text=text[:m.start()]
  alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if b['language']=='fi' else '')+' '
  text=re.sub('[^A-ZÄÖÅ]+' if b['language']=='fi' else '[^A-Z]+',' ',text.upper()).strip()
  c=[text.count(x) for x in alphabet];assert c==b['counts'] and len(text)==b['normalized_length']
  vectors.setdefault(b['language'],[]).append([F(n,len(text)) for n in c]);counts.append({'book':b['book'],'sha256':b['pin']['sha256'],'length':len(text),'counts':c})
 avg={lang:[sum(col)/len(rows) for col in zip(*rows)] for lang,rows in vectors.items()}
 for lang,v in avg.items(): assert all(abs(float(x)-y)<1e-15 for x,y in zip(v,inp['equal_book_probabilities'][lang]))
 return {'pins':pins,'books':counts,'equal_book_rational':{k:[str(x) for x in v] for k,v in avg.items()},'status':'PASS'}
if __name__=='__main__':
 result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'controls':controls(),'inputs':pin_and_count()}
 (ROOT/'PREFLIGHT.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({'controls':result['controls'],'books':len(result['inputs']['books']),'status':'PASS'}))

# Independent fixture-only implementations. A carrier is a sequence of physical
# labels; no producer measurements or result algorithms are consulted.
def encode(words, actions, readers, initial):
 rows=[]
 for word in words:
  deck=tuple(initial); row=[]
  for a in word:
   row.append(deck[readers[a]])
   deck=evolve(deck,actions[a])
  rows.append(row)
 return rows

def decode(rows, actions, readers, initial):
 decoded=[]
 for row in rows:
  deck=tuple(initial); word=[]
  for c in row:
   where=deck.index(c)
   a=readers.index(where)
   word.append(a);deck=evolve(deck,actions[a])
  decoded.append(word)
 return decoded

def trace(words,rows,maxlag=64):
 data=[]
 for i in range(len(rows)):
  for j in range(i+1,len(rows)):
   fork=next((t for t,(a,b) in enumerate(zip(words[i],words[j])) if a!=b),None)
   if fork is None: raise ValueError('no fork')
   occ=[];risk=[];first=[];live=True
   for lag in range(1,maxlag+1):
    t=fork+lag
    if t>=min(len(rows[i]),len(rows[j])): break
    hit=int(rows[i][t]==rows[j][t]);occ.append(hit);risk.append(int(live));first.append(int(live and hit));live=live and not hit
   data.append({'pair':[i,j],'fork':fork,'occ':occ,'risk':risk,'first':first})
 return data

def paired_sign(values):
 n=len(values);obs=abs(sum(values));count=0
 for mask in range(1<<n):
  s=sum(v if (mask>>i)&1 else -v for i,v in enumerate(values))
  count+=abs(s)>=obs
 return F(count,1<<n)

def holm(ps,alpha=F(1,20)):
 ordered=sorted(range(len(ps)),key=lambda i:(ps[i],i));out=[False]*len(ps);continue_=True
 for rank,i in enumerate(ordered):
  continue_=continue_ and ps[i]<=alpha/F(len(ps)-rank)
  out[i]=continue_
 return out

def fixture_tests():
 # Exact, deterministic faults at the interfaces and lag boundaries.
 import random
 rng=random.Random(539009000);n=11;read=list(range(9));initial=list(range(n));actions=[]
 for a in range(9):
  x=list(range(n));x[0],x[a]=x[a],x[0];actions.append(x)
 positive=[];zero=[]
 for group in range(16):
  # Distinct seeded words and affine initial label permutations for each group.
  init=initial[group%n:]+initial[:group%n]
  common=[rng.randrange(9) for _ in range(65)]
  shared=[[i]+common for i in range(9)]
  split=[[i]+[(common[t]+i)%9 for t in range(65)] for i in range(9)]
  x=encode(shared,actions,read,init);y=encode(split,actions,read,init)
  assert decode(x,actions,read,init)==shared and decode(y,actions,read,init)==split
  a=trace(shared,x);b=trace(split,y)
  assert len(a)==36 and all(len(z['occ'])==64 for z in a+b)
  sa=sum(sum(z['occ'][:32]) for z in a);sb=sum(sum(z['occ'][:32]) for z in b)
  positive.append(sa-sb);zero.append(sa-sa)
 assert all(x>0 for x in positive),positive
 # Exercise all six simultaneously through Holm, not merely the p-value helper.
 ps=[paired_sign(positive),paired_sign(zero),paired_sign(zero),paired_sign(zero),paired_sign(zero),paired_sign(zero)]
 assert holm(ps)==[True,False,False,False,False,False]
 # A different action and a shifted carrier must be detected by re-encoding.
 wrong=[list(a) for a in actions];wrong[1]=wrong[2][:]
 assert encode(shared,wrong,read,init)!=x
 bad=[r[:] for r in x];bad[0][1],bad[0][2]=bad[0][2],bad[0][1]
 assert bad!=encode(shared,actions,read,init)
 assert all(a[0]['risk'][i] in (0,1) for i in (3,4,31,63))
 no=trace(shared,x)[0]; assert sum(no['first'])<=1
 return {'groups':16,'positive_differences':positive,'p':str(ps[0]),'holm':holm(ps),'no_effect':str(ps[1]),'status':'PASS','limitations':'Fixture adapter only; no producer-shaped row parser, physical covariance, moment comparison, independent relative-state trace, bootstrap renderer, historical comparator or complete required fault suite.'}

def check_pairing(rows):
 expected={(i,law,family) for i in range(16) for law in ('uniform','weighted') for family in ('K0','WF11','COR38')}
 seen=set()
 for r in rows:
  key=r['id'],r['law'],r['family']
  if key in seen or key not in expected or r['language']!=('en' if r['id']<8 else 'fi'): raise ValueError('invalid pairing')
  seen.add(key)
 if seen!=expected: raise ValueError('missing pair')

def extended_controls():
 import tempfile
 rows=[{'id':i,'language':'en' if i<8 else 'fi','law':law,'family':fam,'value':0} for i in range(16) for law in ('uniform','weighted') for fam in ('K0','WF11','COR38')]
 check_pairing(rows)
 bad=[x.copy() for x in rows];bad[0]['id']=1
 try: check_pairing(bad);raise AssertionError('accepted ID swap')
 except ValueError: pass
 bad=[x.copy() for x in rows];bad[0]['language']='fi'
 try: check_pairing(bad);raise AssertionError('accepted language swap')
 except ValueError: pass
 # Comparing data themselves, not just newly refreshed manifests, detects both numerical and prose edits.
 with tempfile.TemporaryDirectory(dir=ROOT/'generated') as tmp:
  base=pathlib.Path(tmp);a=base/'a';b=base/'b';a.mkdir();b.mkdir()
  def write(d,number,prose):
   (d/'number.json').write_text(json.dumps({'x':number}));(d/'report.txt').write_text(prose)
   (d/'manifest.json').write_text(json.dumps({x:sha(d/x) for x in ('number.json','report.txt')}))
  def equal():return all((a/x).read_bytes()==(b/x).read_bytes() for x in ('number.json','report.txt'))
  write(a,1,'value=1');write(b,1,'value=1');assert equal()
  write(b,2,'value=1');assert not equal()
  write(b,1,'value=2');assert not equal()
 return {'fixture_rows':len(rows),'paired_id_and_language_faults':'rejected','rehash_numeric_and_prose_faults':'rejected','status':'PASS'}
