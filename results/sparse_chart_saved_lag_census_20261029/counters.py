"""Independent lag enumerator and equality-bit run scanner; c1 bodies supplied."""
from itertools import combinations, groupby
from fractions import Fraction
from math import log

def direct(a,b):
 n=min(len(a),len(b)); d=next((i for i in range(n) if a[i]!=b[i]),None)
 bits=[None]*64
 if d is not None and d>0:
  for k in range(1,65):
   if d+k<n: bits[k-1]=int(a[d+k]==b[d+k])
 return d,bits

def scan(a,b):
 # This counter constructs the complete same-clock bit vector first.
 flags=[int(x==y) for x,y in zip(a,b)]
 try: d=flags.index(0)
 except ValueError: d=None
 bits=([None]*64 if d is None or d==0 else (flags[d+1:d+65]+[None]*64)[:64])
 return d,bits,run_bits(bits)

def run_bits(bits):
 runs=[]; start=None
 for i,v in enumerate(bits+[None],1):
  if v==1 and start is None: start=i
  if v!=1 and start is not None: runs.append([start,i-1]); start=None
 return runs

def packet(messages):
 pairs=[]; counts=[0]*64; opp=[0]*64; hist={}
 for (i,a),(j,b) in combinations(enumerate(messages),2):
  d,x=direct(a,b); d2,y,runs=scan(a,b); assert (d,x)==(d2,y)
  for k,v in enumerate(x):
   if v is not None: opp[k]+=1;counts[k]+=v
  for l,r in runs: hist[str(r-l+1)]=hist.get(str(r-l+1),0)+1
  pairs.append({'i':i,'j':j,'d':d,'bits':x,'runs':runs})
 return {'counts':counts,'opportunities':opp,'runs':hist,'pairs':pairs}

def frac(n,d): return Fraction(n,d) if d else None

def summary(row):
 c=row['counts'];o=row['opportunities']; ranges=[(0,4),(4,8),(8,16),(16,32),(32,64)]
 cs=[sum(c[a:b]) for a,b in ranges]; os=[sum(o[a:b]) for a,b in ranges]; s=sum(cs[:4]);
 f1=frac(cs[0],s);f4=frac(cs[3],s)
 slope=None
 if all(os[:4]):
  xs=[2.5,6.5,12.5,24.5];ys=[log((cs[i]+.5)/os[i]) for i in range(4)]; w=os[:4];xm=sum(x*t for x,t in zip(xs,w))/sum(w);ym=sum(y*t for y,t in zip(ys,w))/sum(w); den=sum(t*(x-xm)**2 for x,t in zip(xs,w));slope=sum(t*(x-xm)*(y-ym) for x,y,t in zip(xs,ys,w))/den if den else None
 # RF = (C1/O1)/((C2+C3+C4)/(O2+O3+O4)) divided by
 # (C4/O4)/((C2+C3)/(O2+O3)), using extended arithmetic.
 def div(a,b):
  if a is None or b is None:return None
  if b==0:return 'inf' if a!=0 else None
  if a=='inf':return None if b=='inf' else 'inf'
  if b=='inf':return Fraction(0)
  return a/b
 r1=div(frac(cs[0],os[0]),frac(sum(cs[1:4]),sum(os[1:4])));r4=div(frac(cs[3],os[3]),frac(sum(cs[1:3]),sum(os[1:3])));rf=div(r1,r4)
 lengths=[int(k) for k,v in row['runs'].items() for _ in range(v)]
 return {'bins':cs,'bin_opportunities':os,'S2':s if sum(os[:4]) else None,'early':cs[0]+cs[1] if sum(os[:2]) else None,'E8':frac(cs[0]+cs[1],s),'F_early':f1,'F_late':f4,'slope':slope,'R_early_over_R_flat':rf,'RF':frac(sum(v*int(k) for k,v in row['runs'].items() if int(k)>=2),sum(c)),'Lmax':max(lengths,default=0),'N4':sum(v for k,v in row['runs'].items() if int(k)>=4),'N8':sum(v for k,v in row['runs'].items() if int(k)>=8)}
