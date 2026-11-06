"""Public-clock sparse banks: ordinary Noita puzzle machines, free glyph names."""
from m87_1091_common import *
from functools import lru_cache
NAMES=['INLAY','RESIST','SCRIM','GOLDSEAM','WIRELOOP','WAXLIFT','GLAZE3','RESIST5','HATCH7','SEAM11','FOIL13','ETCH17']
GAPS=[(0,13),(1,8),(2,20),(4,15),(7,18),(9,23)]
PERIODS=[0]*6+[3,5,7,11,13,17]
def recipe(name,n=83,A=27):
 i=NAMES.index(name);pair=GAPS[i%6]
 if n==83:
  gaps=[4 if a in pair else 3 for a in range(A)];bank=[sum(gaps[:a]) for a in range(A)]
  assert sum(gaps)==n
 else:bank=[2*a for a in range(A)]
 return dict(name=name,n=n,A=A,bank=bank,period=PERIODS[i],switch=49 if n==83 else 5,gap4_indices=list(pair),chart_rule='Cycle the complement of B+q(switch), ordered by (x*x+(b+1)*x)%n,x, by7*b+1; body0 identity.')
def clock_value(m,t):return (t+(t//m['period'] if m['period'] else 0))%m['n']
@lru_cache(None)
def _chart(n,bank,period,switch,b):
 p=list(range(n))
 if b==0:return tuple(p)
 q=(switch+(switch//period if period else 0))%n;fixed={(a+q)%n for a in bank}
 route=sorted(set(range(n))-fixed,key=lambda x:((x*x+(b+1)*x)%n,x));shift=(7*b+1)%len(route)
 for k,x in enumerate(route):p[x]=route[(k+shift)%len(route)]
 return tuple(p)
def chart(m,b):return _chart(m['n'],tuple(m['bank']),m['period'],m['switch'],b)
def sites(m,b,t):
 q=clock_value(m,t);ph=chart(m,b)
 return [(x+q)%m['n'] if t<m['switch'] else ph[(x+q)%m['n']] for x in m['bank']]
def encode(m,pt,naming,fault=0):
 out=[];elapsed=0
 for b,row in enumerate(pt):
  cy=[]
  for t,a in enumerate(row):
   tt=t+int(fault==1)+(elapsed if fault==2 else 0)
   cy.append(naming[sites(m,b,tt)[a]])
  elapsed+=len(row)
  if fault==3 and cy:cy[-1]=(cy[-1]+1)%m['n']
  out.append(cy)
 return out
def decode_key(m,ct,naming):
 pos={y:x for x,y in enumerate(naming)};pt=[]
 for b,row in enumerate(ct):
  pr=[]
  for t,y in enumerate(row):
   inv={x:a for a,x in enumerate(sites(m,b,t))}
   if pos[y] not in inv:return None
   pr.append(inv[pos[y]])
  pt.append(pr)
 return pt
def anatomy(m):
 n=m['n'];steps=[(clock_value(m,t+1)-clock_value(m,t))%n for t in range(136)]
 collisions=[]
 for b in range(9):
  for t in range(135):
   if set(sites(m,b,t))&set(sites(m,b,t+1)):collisions.append([b,t])
 assert not collisions
 # The actual update D_t -> D_(t+1) is an explicitly known permutation.
 return dict(no_double_proof='Consecutive occupied banks disjoint at every clock; gaps>=3 and increments1/2; switch chart fixes its first occupied bank.',checked_adjacent_bank_pairs=9*135,collisions=collisions,source_injective=True,hidden_update_alternatives_per_letter=1,hidden_update_bits_per_letter=0,source_letter_alternatives=27,source_letter_bits=math.log2(27),naming_bits=math.lgamma(n+1)/math.log(2),public_update='Only body number and output index; neither source letters nor glyph numeric values select an update.',transport='For a copied span after switch whose clock differences are constant, F_b C^delta F_a^-1 transports every label; irregular body charts can make these partial maps noncommute. Jitter recipes may lose constant differences.',fork_and_mask='Same public chart at every equal body clock before49: equality iff source rank agrees. The joined source installs all36forks and exact49mask; no crib is inferred from a detected copy.',flatness='83-cycle clock spreads sparse bank emissions; fixed4prose plants must independently meet Pearson<=180 and all83labels. This is empirical admission, not a uniformity theorem.',clock_steps=sorted(set(steps)))
