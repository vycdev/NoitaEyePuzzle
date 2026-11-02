"""781 literal source detector and geometry, with exact uncapped868 cycles."""
from common894 import *
from metrics894 import cycles
LIB=None
def graph(windows):
 u=UF()
 for i,j,d,s,t in windows:
  for k in range(s,t):u.union(OFF[i]+k,OFF[j]+k+d)
 cc=[v for v in u.components()if len(v)>1];ss=sorted(map(len,cc));body=lambda p:max(i for i,o in enumerate(OFF)if p>=o)
 confined=sum(any({body(p)for p in c}<=set(g)for g in GROUPS)for c in cc)
 used={body(p)for c in cc for p in c}
 return dict(R=sum(ss),J=len(ss),largest=max(ss,default=0),component_sizes=ss,class_histogram={str(k):v for k,v in collections.Counter(ss).items()},confinement=confined/len(cc)if cc else None,bodies_in_no_class=[i for i in range(9)if i not in used])
def literal_windows(pt,slow=False):
 global LIB
 if slow:
  wins=[]
  for i,j in itertools.combinations(range(9),2):
   for d in range(1-L[i],L[j]):
    if not d:continue
    lo=max(0,-d);hi=min(L[i],L[j]-d);start=None
    for t in range(lo,hi+1):
     eq=t<hi and pt[i][t]==pt[j][t+d]
     if eq and start is None:start=t
     if not eq and start is not None:
      if t-start>=24:wins.append((i,j,d,start,t))
      start=None
  return wins
 if LIB is None:
  LIB=C.CDLL(str(G/'census894.dylib'));LIB.census781.argtypes=[C.POINTER(C.c_int),C.c_int,C.POINTER(C.c_int),C.c_int]
 xs=(C.c_int*1027)(*sum(pt,[]));capacity=256
 while True:
  out=(C.c_int*(capacity*5))();n=LIB.census781(xs,0,out,capacity)
  if n>=0:break
  capacity*=2
 return [tuple(out[5*k:5*k+5])for k in range(n)]
def measure(pt,slow=False):
 wins=literal_windows(pt,slow);g=graph(wins);raw,exact=cycles(wins);lens=[t-s for i,j,d,s,t in wins]
 # Literal windows are maximal, hence there are no positive-overlap intervals
 # at one pair/offset left to merge. All charts here are the identity: pinned
 # noncommuting>=119 is false, so full cipher MF is necessarily false.
 return dict(**g,M=len(wins),passages=len(wins),windows=wins,lengths=lens,length_range=[min(lens),max(lens)]if lens else None,offsets=[d for i,j,d,s,t in wins],closures=raw,closures_exact=exact,MF=False,M12_small=len(wins)>=12 and g['largest']<=5,MAPX=len(wins)>=12 and g['largest']<=5 and len(wins)>=18 and g['confinement']==1 and len(g['bodies_in_no_class'])>=2)
