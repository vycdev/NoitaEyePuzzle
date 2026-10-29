"""Independent direct Python counters, without importing the JS implementation."""
from collections import Counter,defaultdict
from itertools import combinations,groupby
from statistics import mean
ALL=['AC6','SHORT_RUN','GAP_CV2','HAZARD_3_MINUS_1','EW_CONTRAST','AC4_EXCESS','PATTERN3','CONTEXT3']
OPEN=[24,24,24,5,9,5,20,20,20]
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
def risk(a):
 return (a[3]+.5)/(a[3]+a[2]+1)-(a[1]+.5)/(a[1]+a[0]+1)
def finish(c,which):
 a=list(map(risk,c['lags']));out={}
 for name in which:
  if name=='AC6':out[name]=sum(a)/6
  elif name=='SHORT_RUN':out[name]=sum(c['runs'][1:])/sum(c['runs']) if sum(c['runs']) else 0
  elif name=='GAP_CV2':
   n,s,q=c['gaps'];out[name]=n*q/(s*s)-1 if s else 0
  elif name=='HAZARD_3_MINUS_1':out[name]=(c['haz'][1][1]+.5)/(c['haz'][1][0]+1)-(c['haz'][0][1]+.5)/(c['haz'][0][0]+1)
  elif name=='EW_CONTRAST':out[name]=(c['ew'][0][1]+.5)/(c['ew'][0][0]+1)-(c['ew'][1][1]+.5)/(c['ew'][1][0]+1)
  elif name=='AC4_EXCESS':out[name]=a[3]-(a[1]+a[2]+a[4]+a[5])/4
  elif name=='PATTERN3':out[name]=risk(c['pattern'])
  elif name=='CONTEXT3':out[name]=(c['context'][1]+.5)/(c['context'][0]+1)
  else:raise ValueError(name)
 return out

def measure(S,which=ALL,drop=-1):
 c=dict(lags=[[0]*4 for _ in range(6)],runs=[0]*12,gaps=[0]*3,haz=[[0,0],[0,0]],ew=[[0,0],[0,0]],pattern=[0]*4,context=[0,0])
 def pattern(s):return tuple(s[a]==s[b] for a,b in [(0,1),(0,2),(1,2)])
 for i,j in combinations([k for k in range(len(S)) if k!=drop],2):
  left,right=S[i],S[j];end=min(len(left),len(right));d=next((p for p in range(end) if left[p]!=right[p]),end)
  seq=[int(left[t]==right[t]) for t in range(d+1,end)]
  if set(which)&{'AC6','AC4_EXCESS'}:
   for lag in range(1,7):
    tab=Counter(zip(seq,seq[lag:]))
    c['lags'][lag-1]=[c['lags'][lag-1][a*2+b]+tab[a,b] for a in range(2) for b in range(2)]
  if 'SHORT_RUN' in which:
   for val,group in groupby(seq):
    length=sum(1 for _ in group)
    if val and length<=12:c['runs'][length-1]+=1
  if 'GAP_CV2' in which:
   hits=[p for p,v in enumerate(seq) if v]
   gaps=[b-a for a,b in zip(hits,hits[1:])]
   c['gaps']=[x+y for x,y in zip(c['gaps'],[len(gaps),sum(gaps),sum(g*g for g in gaps)])]
  if 'HAZARD_3_MINUS_1' in which:
   for h,z in enumerate([1,3]):
    observations=[seq[t+z+1] for t in range(len(seq)-z-1) if seq[t:t+z+1]==[1]+[0]*z]
    c['haz'][h][0]+=len(observations);c['haz'][h][1]+=sum(observations)
  if 'EW_CONTRAST' in which:
   k=0 if NAMES[i].startswith('east')!=NAMES[j].startswith('east') else 1
   c['ew'][k][0]+=len(seq);c['ew'][k][1]+=sum(seq)
  if 'PATTERN3' in which:
   for t in range(d+4,end):
    x=int(pattern(left[t-3:t])==pattern(right[t-3:t]));y=int(left[t]==right[t]);c['pattern'][2*x+y]+=1
 if 'CONTEXT3' in which:
  for i,s in enumerate(S):
   if i==drop:continue
   for u,v in combinations(range(OPEN[i],len(s)-3),2):
    if s[u:u+3]==s[v:v+3]:c['context'][0]+=1;c['context'][1]+=int(s[u+3]==s[v+3])
 return dict(counts=c,values=finish(c,which))

def card(S):
 """Only the pilot's predeclared confound scalars, independently defined."""
 counts=Counter(x for s,o in zip(S,OPEN) for x in s[o:]);N=sum(counts.values())
 b=(83*sum(v*v for v in counts.values())-N*N)/N
 returns=early=0
 for s,t in combinations(S,2):
  n=min(len(s),len(t));d=next((k for k in range(n) if s[k]!=t[k]),n)
  for k in range(d+1,min(n,d+33)):
   hit=s[k]==t[k];returns+=hit;early+=hit and k<=d+8
 return dict(E8=early/returns if returns else 0,S2=returns,b=b)
