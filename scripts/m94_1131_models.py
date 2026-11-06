"""Marathon94 finite-state puzzle designs, inverted before catalogue calls.

No design stores or updates a whole glyph deck. Homophonic groups expose
source letters; a few integer registers decide their within-group phase.
The TC alternatives expose one graph state and use letter-labelled edges.
"""
from m94_1131_common import *
from functools import lru_cache
ALPH=ABC='abcdefghijklmnopqrstuvwxyz '
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
PERSONAS=['paleomagnetic core demagnetization technician','odontochronology cementum annulus reader','capillary-slip rheometer metrologist','myrmecochory elaiosome morphologist']
MODELS=['WORD_PRISM','VOWEL_PRISM','CHANGE_PRISM','PAIR_SPECTRUM','MATCH_TC','LAG_MATCH_TC','CLOCK_TRIADS','FREQ_CLOCK','SQRT_CLOCK','RUN_CYCLE','CONTEXT_CUT','POSITION_BEND']
NEW=set(MODELS[:6])
# Standard English frequencies are design constants, not fitted to the Eye packet.
WEIGHTS=[82,15,28,43,127,22,20,61,70,2,8,40,24,67,75,19,1,60,63,91,28,10,24,2,20,1,180]
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5
TREE=[(i,j,fork(i,j)) for i in range(9) for j in range(i+1,9)]
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def pattern(x):
 seen={};return [seen.setdefault(a,len(seen)) for a in x]
@lru_cache(None)
def sizes(model,n=83,A=27):
 if n!=83:return tuple([n//A+(i<n%A) for i in range(A)])
 if model in ['CLOCK_TRIADS','RUN_CYCLE','CONTEXT_CUT','PAIR_SPECTRUM']:return tuple([3]*26+[5])
 w=[math.sqrt(x) if model=='SQRT_CLOCK' else x for x in WEIGHTS]
 out=[2]*A
 # Hamilton allocation of the remaining29 slots with deterministic ties.
 ideal=[(n-2*A)*x/sum(w) for x in w];whole=list(map(int,ideal))
 out=[a+b for a,b in zip(out,whole)]
 for i in sorted(range(A),key=lambda i:(-(ideal[i]-whole[i]),i))[:n-sum(out)]:out[i]+=1
 assert sum(out)==n and min(out)>=2
 return tuple(out)
@lru_cache(None)
def chart(b,k,n=83):
 if b==0:return tuple(range(n))
 p=list(range(n));random.Random(113100000+10000*n+100*b+k).shuffle(p)
 return tuple(p)
@lru_cache(None)
def tc_table(k,n=83,A=27):
 """Edge-disjoint derangements via exact deterministic bipartite matching.

 Each source colour is a permutation; every row has A distinct destinations.
 Priorities use a different site-distance necklace for each source colour.
 """
 used=[{x} for x in range(n)];ans=[]
 for a in range(A):
  prefs=[]
  for x in range(n):
   prefs.append(sorted((y for y in range(n) if y not in used[x]),key=lambda y:(((x*x+3*y*y+(a+1)*x*y+17*k*y)%n),((y-x)*(a+2+k))%n,y)))
  dest=[-1]*n
  def augment(x,seen):
   for y in prefs[x]:
    if y in seen:continue
    seen.add(y)
    if dest[y]<0 or augment(dest[y],seen):dest[y]=x;return True
   return False
  for x in range(n):assert augment(x,set())
  row=[0]*n
  for y,x in enumerate(dest):row[x]=y
  assert sorted(row)==list(range(n)) and all(row[x] not in used[x] for x in range(n))
  for x in range(n):used[x].add(row[x])
  ans.append(tuple(row))
 return tuple(ans)
def initial(model,k,n=83,A=27):return (0,-1,0,0,0,0) # q,previous,last_tag,word_count,vowel_count,change_count

def step(model,k,state,a,t,n=83,A=27):
 q,prev,lasttag,words,vowels,changes=state
 if model in ['MATCH_TC','LAG_MATCH_TC']:
  table=tc_table(k,n,A)
  colour=a if model=='MATCH_TC' else (a+(prev+1))%A
  z=table[colour][q]
 else:
  ss=sizes(model,n,A);m=ss[a];offset=sum(ss[:a])
  if model=='WORD_PRISM':tag=(t+(a%3+1)*words+k*a)%m
  elif model=='VOWEL_PRISM':tag=(t+(a%3+1)*words+(a%2+1)*vowels+k*a)%m
  elif model=='CHANGE_PRISM':tag=(t+(a%3+1)*changes+k*a)%m
  elif model=='PAIR_SPECTRUM':tag=(t+((prev+1)*(a+1)+(prev+1)**2)+k*a)%m
  elif model in ['CLOCK_TRIADS','FREQ_CLOCK','SQRT_CLOCK']:tag=(t+k*a)%m
  elif model=='RUN_CYCLE':tag=(lasttag+1)%m if a==prev else (t+k*a)%m
  elif model=='CONTEXT_CUT':tag=(0 if prev==a else 1+(prev+1+k)%max(1,m-1))%m
  elif model=='POSITION_BEND':tag=(t*(t+1)//2+k*a)%m
  else:raise ValueError(model)
  z=offset+tag
 return z,(z,a,z-sum(sizes(model,n,A)[:a]) if model not in ['MATCH_TC','LAG_MATCH_TC'] else 0,words+(a==A-1),vowels+(a in [0,4,8,14,20]),changes+(prev>=0 and prev!=a))
def relevant(model,state):
 q,prev,lasttag,w,v,c=state
 if model=='MATCH_TC':return (q,)
 if model=='LAG_MATCH_TC':return (q,prev)
 if model=='WORD_PRISM':return (w,)
 if model=='VOWEL_PRISM':return (w,v)
 if model=='CHANGE_PRISM':return (prev,c)
 if model=='PAIR_SPECTRUM':return (prev,)
 if model=='RUN_CYCLE':return (prev,lasttag)
 if model=='CONTEXT_CUT':return (prev,)
 return ()
def encode(model,key,pt,n=83,A=27,switch=49,trace=False):
 k,u,v=key;out=[];tr=[]
 for b,row in enumerate(pt):
  state=initial(model,k,n,A);cy=[];states=[state]
  for t,a in enumerate(row):
   z,state=step(model,k,state,a,t,n,A);site=z if t<switch else chart(b,k,n)[z];cy.append((u*site+v)%n);states.append(state)
  out.append(cy);tr.append(states)
 return (out,tr) if trace else out

def decode(model,key,ct,n=83,A=27,switch=49):
 k,u,v=key;ui=pow(u,-1,n);out=[]
 for b,row in enumerate(ct):
  state=initial(model,k,n,A);pt=[];iv={y:x for x,y in enumerate(chart(b,k,n))}
  for t,y in enumerate(row):
   site=(ui*(y-v))%n;z=site if t<switch else iv[site]
   if model not in ['MATCH_TC','LAG_MATCH_TC','LIFT_TC166']:
    ss=sizes(model,n,A);a=0
    while a<A and z>=sum(ss[:a+1]):a+=1
    if a==A:return None
    zz,ns=step(model,k,state,a,t,n,A)
    if zz!=z:return None
   else:
    opts=[(a,step(model,k,state,a,t,n,A)) for a in range(A)];opts=[(a,x) for a,x in opts if x[0]==z]
    if len(opts)!=1:return None
    a,(zz,ns)=opts[0]
   pt.append(a);state=ns
  out.append(pt)
 return out

def transport(model):
 if model in ['CLOCK_TRIADS','FREQ_CLOCK','SQRT_CLOCK','WORD_PRISM','VOWEL_PRISM']:
  return 'A true copied string at arbitrary offset shifts each source-letter homophone cycle by one constant: clock offset plus entering word/vowel-count differences. Composition with the two public body charts gives one full glyph bijection over the copied outputs. All copy spans lie after49. A detector hit alone does not prove the source-copy premise.'
 if model=='CHANGE_PRISM':return 'After the first common source symbol, the difference between change counters is constant. A copied block with its preceding source symbol shared has one constant rotation per letter group, conjugated by its two body charts. The builder discloses this one-character context premise and the screen checks actual detected interiors.'
 return 'No universal copy-isomorph theorem is claimed. The exact entering-state paths must give identical equality patterns over an actual copied source block; a literal finite arrow map then certifies that block and extends to a bijection. Admission requires the1054 nonzero-offset copy/closure/noncommutation screen; failure rejects this design/source contract, not the broader TC family.'
