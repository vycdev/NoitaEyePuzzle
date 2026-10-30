"""Alternate raw lag, diagonal literal unions, maps, discovery and graph checker."""
import itertools,collections
import graph_definition as GD
from sources import lcp

def alternate(S,pt):
 counts=[0]*64;opps=[0]*64
 for a,b in itertools.combinations(S,2):
  d=lcp(a,b)
  if d==0 or d==min(len(a),len(b)):continue
  for t in range(d+1,min(len(a),len(b),d+65)):
   opps[t-d-1]+=1
   if a[t]==b[t]:counts[t-d-1]+=1
 totals={16:0,24:0,32:0};exposure=0
 for a,b in itertools.permutations(pt,2):
  d=lcp(a,b);a=a[d:];b=b[d:];exposure+=len(a);marks={k:bytearray(len(a)) for k in totals}
  for off in range(1-len(a),len(b)):
   lo=max(0,-off);hi=min(len(a),len(b)-off);start=lo
   for i in range(lo,hi+1):
    if i==hi or a[i]!=b[i+off]:
     length=i-start
     for k in totals:
      if length>=k:marks[k][start:i]=b'\1'*length
     start=i+1
  for k in totals:totals[k]+=sum(marks[k])
 return counts,opps,{str(k):{'covered':v,'denominator':exposure,'rate':v/exposure if exposure else None} for k,v in totals.items()}
def maps(c):
 for h in c['H']:
  a=c['S'][h['i']][h['start']:h['end']];b=c['S'][h['j']][h['other_start']:h['other_end']];pairs=set(zip(a,b))
  assert len(a)==len(b)==h['length'] and h['other_start']-h['start']==h['offset']
  assert pairs==set(map(tuple,h['arrows'])) and len({x for x,y in pairs})==len({y for x,y in pairs})==len(pairs)
  assert h['distinct']==len(pairs) and h['strength']==len(a)-len(pairs) and h['literal_equalities']==sum(x==y for x,y in zip(a,b))
 return len(c['H'])
def slow_discover(S):
 cuts=[max([0]+[lcp(s,t) for t in S[:i]]) for i,s in enumerate(S)];out=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   x,y=S[i],S[j]
   for off in range(1-len(x),len(y)):
    lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(x),len(y)-off)
    if hi-lo<24:continue
    prior=-1
    for start in range(lo,hi):
     forward={};reverse={};e=start;ident=0
     while e<hi:
      a,b=x[e],y[e+off]
      if (a in forward and forward[a]!=b) or (b in reverse and reverse[b]!=a):break
      forward[a]=b;reverse[b]=a;ident+=a==b;e+=1
     length=e-start
     if e>prior and length>=24 and 4*ident<=length and length-len(forward)>=3:
      out.append((i,j,start,e,start+off,e+off,off,length,length-len(forward),len(forward),ident,tuple(sorted(forward.items()))))
     prior=max(prior,e)
 return sorted(out)
def hkey(h):return tuple(h[k] for k in ('i','j','start','end','other_start','other_end','offset','length','strength','distinct','literal_equalities'))+(tuple(sorted(map(tuple,h['arrows']))),)
def check(c,r,slow=False):
 a,o,cov=alternate(c['S'],c['pt']);assert a==r['lag_counts'] and o==r['opportunities'];assert cov==r['coverage'];n=maps(c)
 g=GD.count(c['S'],c['H']);assert all(g[k]==v for k,v in r['graph'].items()),(g,r['graph'])
 if slow:assert slow_discover(c['S'])==sorted(map(hkey,c['H']))
 return n
