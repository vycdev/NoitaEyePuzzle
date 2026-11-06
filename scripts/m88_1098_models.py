"""Finite keyword banks, body toggles and clock schedules for the Eye puzzle."""
from m88_1098_common import *
NAMES=['REED16','ROTOR4','OFFSET4','SWITCH8','ROUTE16','ORDER24','GAP5','GAP26','PULSE4','PHASE7','RATE8','OCTAVE24']
SIZES=[16,16,16,8,16,24,27,702,16,7,256,16777216]
NEW=set(NAMES[:7])
def basebank(n=83,A=27,seed=10980017):
 if n!=83:return [2*a for a in range(A)]
 gaps=[2]*7+[3]*11+[4]*9;random.Random(seed).shuffle(gaps)
 return [sum(gaps[:a]) for a in range(A)]
def member(name,key,n=83,A=27):
 assert name in NAMES and 0<=key<SIZES[NAMES.index(name)]
 bank=basebank(n,A);switch=49 if n==83 else 5
 if name=='REED16':bank=basebank(n,A,10980017+key*31)
 if name in ['PULSE4','PHASE7','RATE8','OFFSET4']:
  gaps=[4 if a in [3,19] else 3 for a in range(A)]
  bank=[sum(gaps[:a]) for a in range(A)] if n==83 else [2*a for a in range(A)]
 if name=='SWITCH8':switch+=1+key
 if name=='ORDER24':
  perm=list(itertools.permutations(range(1,min(A,5))))[key%math.factorial(min(A,5)-1)]
  bank=[bank[0]]+[bank[a] for a in perm]+bank[min(A,5):]
 if name in ['GAP5','GAP26'] and n==83:
  gaps=[3]*A
  if name=='GAP5':gaps[key]=5
  else:
   pair=[p for p in itertools.permutations(range(A),2)][key];gaps[pair[0]]=2;gaps[pair[1]]=6
  bank=[sum(gaps[:a]) for a in range(A)]
 return dict(name=name+'_'+str(key),family=name,key=key,n=n,A=A,bank=bank,switch=switch,source_order=ABC[:A],key_count=SIZES[NAMES.index(name)],period=0)
def clock_value(m,b,t):
 q=t;name=m['family'];key=m['key'];s=m['switch']
 if t>=s:
  if name=='OFFSET4' and b:q+=(key>>((b-1)%4))&1
  elif name=='PULSE4':q+=sum((key>>(j%4))&1 for j in range(t-s+1))
  elif name=='PHASE7':q+=(t-s+key)//7-key//7
  elif name=='RATE8' and b:q+=(t-s+1)*((key>>(b-1))&1)
 return q%m['n']
@lru_cache(None)
def _chart(n,bank,s,b,q,k,kind):
 p=list(range(n))
 if b==0:return tuple(p)
 fixed={(a+q)%n for a in bank}
 coeff=b+1+(2*(k+1) if kind=='ROUTE16' else 0)
 route=sorted(set(range(n))-fixed,key=lambda x:((x*x+coeff*x)%n,x))
 shift=7*b+1
 if kind=='OFFSET4':shift+=3
 if kind=='ROTOR4':shift+=1+((k>>((b-1)%4))&1)
 if kind=='OCTAVE24':shift+=1+((k>>(3*(b-1)))&7)
 shift%=len(route)
 for j,x in enumerate(route):p[x]=route[(j+shift)%len(route)]
 return tuple(p)
def chart(m,b):return _chart(m['n'],tuple(m['bank']),m['switch'],b,clock_value(m,b,m['switch']),m['key'],m['family'])
def sites(m,b,t):
 q=clock_value(m,b,t);xs=[(x+q)%m['n'] for x in m['bank']]
 if t>=m['switch']:
  p=chart(m,b);xs=[p[x] for x in xs]
 return xs
def encode(m,pt,naming):return [[naming[sites(m,b,t)[a]] for t,a in enumerate(row)] for b,row in enumerate(pt)]
def anatomy(m):
 bad=[]
 for b in range(9):
  for t in range(135):
   if set(sites(m,b,t))&set(sites(m,b,t+1)):bad.append([b,t])
 return dict(adjacent_bank_checks=1215,collisions=bad,no_double_proof='All static charts are permutations; bank minimum cyclic gap exceeds every adjacent clock increment. At switch the chart fixes its first bank pointwise; offset starts change increment only1or2 on minimum3bank.',public_prefix='All body clocks identical and all charts identity through48, so source equality iff glyph equality preserves36forks and49mask.',transport='On copied tail windows with constant qj(u+k)-qi(s+k), the exact map is sigma Fj C^delta Fi^-1 sigma^-1; nonidentity is measured, never assumed.',hidden_members=m['key_count'],hidden_bits=math.log2(m['key_count']),naming_bits=math.lgamma(m['n']+1)/math.log(2),native=not bad)
def allkeys(name):return range(SIZES[NAMES.index(name)])
# The exact 1094 census is loaded without importing historical directory side effects.
defs(ROOT/'scripts/m87_1091_census.py',{'census'},globals())
