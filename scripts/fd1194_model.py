"""Widened hidden-reader, hidden-class-action Noita deck hosts."""
from fd1194_common import *

def config(B,K,C,frozen=0,n=83,A=27):
 assert A<=B<=n and 2<=K<=4 and C<=A
 cycle=[(x+1)%n for x in range(n)];actions=[cycle]
 edges=[(1,min(4,n-1)),(2,3),(0,min(2,n-1))]
 for u,v in edges[:K-1]:
  tau=list(range(n));tau[u],tau[v]=tau[v],tau[u];actions.append([tau[x]for x in cycle])
 assert len({tuple(u)for u in actions})==K
 pool=[(3*x)%n for x in range(B)]if math.gcd(3,n)==1 else list(range(B))
 naming=math.lgamma(n+1)/math.log(2);readers=sum(math.log2(B-i)for i in range(A));h=C*math.log2(K);total=naming+readers+h
 return dict(name=f'B{B}K{K}C{C}'+('F24'if frozen else'MOVE'),n=n,A=A,B=B,K=K,C=C,frozen=frozen,pool=pool,classes=[a%C for a in range(A)],actions=actions,naming_bits=naming,reader_bits=readers,action_bits=h,mechanism_bits=readers+h,total_paid_bits=total,counting_horizon=total/math.log2(n/A),counting_scope='Exact log2 number of legal encoded keys; first-moment upper bound allowing all A^t texts. No action-label or source-rank quotient. Conditional observational aliases remain overcounts.')

def designs():
 # Balanced sixteen-design fraction over bank/action/class/FROZEN24 axes.
 return [config(B,K,C,f)for B,K,C in [(27,2,2),(27,3,3),(41,2,5),(41,4,27),(55,3,2),(55,4,5),(83,2,3),(83,4,27)]for f in (0,24)]

def draw(m,seed):
 rng=random.Random(seed);sig=list(range(m['n']));rng.shuffle(sig)
 return dict(sigma=sig,readers=rng.sample(m['pool'],m['A']),h=[rng.randrange(m['K'])for _ in range(m['C'])])

def encode(m,key,pt):
 out=[]
 for row in pt:
  deck=key['sigma'].copy();cy=[]
  for t,a in enumerate(row):
   cy.append(deck[key['readers'][a]])
   if t>=m['frozen']:deck=[deck[x]for x in m['actions'][key['h'][m['classes'][a]]]]
  out.append(cy)
 return out

def inverse(m,key,ct):
 out=[]
 for row in ct:
  deck=key['sigma'].copy();pt=[]
  for t,g in enumerate(row):
   lookup={deck[x]:a for a,x in enumerate(key['readers'])}
   if g not in lookup:return None
   a=lookup[g];pt.append(a)
   if t>=m['frozen']:deck=[deck[x]for x in m['actions'][key['h'][m['classes'][a]]]]
  out.append(pt)
 return out

def independent(m,key,pt):
 assert sorted(key['sigma'])==list(range(m['n']))
 assert len(key['readers'])==m['A']and len(set(key['readers']))==m['A']and set(key['readers'])<=set(m['pool'])
 assert len(key['h'])==m['C']and all(0<=h<m['K']for h in key['h'])
 out=[]
 for row in pt:
  D=key['sigma'].copy();cy=[]
  for t,a in enumerate(row):
   assert 0<=a<m['A'];cy.append(D[key['readers'][a]])
   if t<m['frozen']:continue
   old=D.copy();u=m['actions'][key['h'][m['classes'][a]]]
   for dest,src in enumerate(u):D[dest]=old[src]
  out.append(cy)
 return out

def exhaustive(m,ct,crib=None):
 keys=set()
 for sig in itertools.permutations(range(m['n'])):
  for readers in itertools.permutations(m['pool'],m['A']):
   for h in itertools.product(range(m['K']),repeat=m['C']):
    k=dict(sigma=list(sig),readers=list(readers),h=list(h));pt=inverse(m,k,ct)
    if pt is None:continue
    if crib and any(cr>=0 and a!=cr for r,s in zip(pt,crib)for a,cr in zip(r,s)):continue
    keys.add(json.dumps([list(sig),list(readers),list(h)],separators=(',',':')))
 return keys
