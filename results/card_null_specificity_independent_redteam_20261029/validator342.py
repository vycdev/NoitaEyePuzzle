"""Independent physical and null validation, with explicit failure origins."""
from collections import Counter
from itertools import combinations
from scalars342 import OPEN, measure
LENGTHS=(98,102,117,101,136,123,118,119,113)
PREFIX=(24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20)
ARMS=('K0','TB3','LF4','LF3')
class Invalid(ValueError): pass
def require(x,name):
 if not x: raise Invalid(name)
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def shape(S):
 require(len(S)==9 and tuple(map(len,S))==LENGTHS,'shape')
 require(all(type(x)==int and 0<=x<83 for s in S for x in s),'labels')
 require(tuple(lcp(a,b) for a,b in combinations(S,2))==PREFIX,'opening_forks')
 require(all(a!=b for s in S for a,b in zip(s,s[1:])),'doubles')
def physical(k,seq,decode):
 n=len(k['deck']); reads=k['read']; amax=len(reads)
 require(sorted(k['deck'])==list(range(n)) and all(sorted(x)==list(range(n)) for x in k['actions']),'key')
 pos=[0]*n
 for i,v in enumerate(k['deck']):pos[v]=i
 inv=[]
 for action in k['actions']:
  x=[0]*n
  for i,v in enumerate(action):x[v]=i
  inv.append(x)
 spare=next(i for i in range(n) if i not in reads); hist=[0]*k.get('H',0); last=-1; result=[]
 for value in seq:
  sites=[reads[(sum(c*h for c,h in zip(k['coeff'],hist))-i)%amax] for i in range(amax)] if k['id'].startswith('LF') else reads
  loc=pos.copy()
  if last>=0 and pos[last] in sites:
   other=pos.index(spare);loc[last],loc[other]=spare,pos[last]
  if decode:
   require(loc[value] in sites,'physical_decode'); a=sites.index(loc[value]); result.append(a); last=value
  else:
   a=value;require(0<=a<amax,'physical_plaintext'); last=loc.index(sites[a]);result.append(last)
  pos=[inv[a][p] for p in pos]
  if hist:hist=hist[1:]+[a]
 return result
def verify_original(q):
 shape(q['S']);require(len(q['pt'])==9,'physical_shape')
 for pt,ct in zip(q['pt'],q['S']):
  require(physical(q['key'],pt,False)==ct,'physical_reencrypt')
  require(physical(q['key'],ct,True)==pt,'physical_decode')
def verify_null(parent,q):
 a=parent['S']; b=q['S']; P=q['null_receipt']['P'];require(len(b)==9 and list(map(len,b))==list(map(len,a)),'null_shape')
 require(all(Counter(x)==Counter(y) for x,y in zip(a,b)),'histogram')
 require(sorted(P)==list(range(83)),'permutation')
 for h in parent['H']:
  for i,t in ((h['i'],h['start']),(h['j'],h['other_start'])):
   require(all(b[i][t+j]==P[a[i][t+j]] for j in range(h['length'])),'protected_block')
 require(all(x[:o+1]==y[:o+1] for x,y,o in zip(a,b,OPEN)),'protected_opening')
 shape(b)
def validate(records, ids):
 expected={(t,a,c) for t in ids for a in ARMS for c in (False,True)}; got={}
 for q in records:
  key=(q['trial'],q.get('parent_id',q['id']),bool(q.get('control',False)))
  require(key in expected,'unexpected_packet');require(key not in got,'duplicate_packet');got[key]=q
 require(set(got)==expected,'missing_packet')
 for t in ids:
  for a in ARMS:
   p=got[t,a,False];n=got[t,a,True];verify_original(p);verify_null(p,n)
 return got
def verify_scores(got,scores):
 require(set(got)==set(scores),'score_keys')
 for k,q in got.items():require(measure(q['S'],q['H'])==scores[k],'scalar_counts')
def compare_regeneration(first,second):
 require(len(first)==len(second),'regeneration_length')
 for a,b in zip(first,second):
  for key in ('trial','id','S','H','pt','key','null_receipt','source_hash'):
   require(a.get(key)==b.get(key),'seed_regeneration')
