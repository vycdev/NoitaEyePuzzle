"""Frozen card reference calibration; no producer imports."""
import bisect,collections,math
H=('flatness','b','bc','T_b','T_bc','EW_raw','EW_b','EW_bc','C6','F_early','F_late','slope','E8','P8','first_event_H','rise')
def num(x): return math.inf if x=='INF' else x
def quant_sorted(a,p):
 return a[max(0,min(len(a)-1,math.ceil(p*len(a))-1))] if a else None
def excluded_quant(a,x,p):
 n=len(a)-(x is not None)
 if not n:return None
 k=max(0,min(n-1,math.ceil(p*n)-1))
 if x is not None and bisect.bisect_left(a,num(x))<=k:k+=1
 return a[k]
def calibrate(target,refs,fault=None):
 if len(refs)<2:return {'n_reference':len(refs),'undefined':True}
 cols={f:sorted(num(r[f]) for r in refs if r[f] is not None) for f in H}
 bands={f:(quant_sorted(cols[f],.025),quant_sorted(cols[f],.975)) for f in H}
 def bad(x,lo,hi):return x is None or (lo is not None and ((num(x)<=lo or num(x)>=hi) if fault=='inclusive_band' else (num(x)<lo or num(x)>hi)))
 outside=[f for f in H if bad(target[f],*bands[f])]
 counts=[]
 for r in refs:
  counts.append(sum(bad(r[f],excluded_quant(cols[f],r[f],.025),excluded_quant(cols[f],r[f],.975)) for f in H))
 n=len(refs);c=len(outside)
 def serial(x):return 'INF' if x==math.inf else x
 return {'n_reference':n,'count':c,'p':(sum((v<c if fault=='tail_direction' else v>c) for v in counts)+.5*sum(v==c for v in counts))/n,'outliers':outside,'bands':{f:[serial(x) for x in bands[f]] for f in H},'reference_count_distribution':dict(sorted(collections.Counter(map(str,counts)).items())),'rank_resolution':.5/n}
def brute(target,refs):
 if len(refs)<2:return None
 def val(x):return math.inf if x=='INF' else x
 def count(row,rr):
  z=0
  for f in H:
   a=sorted(val(q[f]) for q in rr if q[f] is not None)
   x=row[f]
   if x is None:z+=1
   elif a:
    lo=a[max(0,math.ceil(.025*len(a))-1)];hi=a[max(0,math.ceil(.975*len(a))-1)]
    z+=val(x)<lo or val(x)>hi
  return z
 obs=count(target,refs);counts=[count(r,refs[:i]+refs[i+1:]) for i,r in enumerate(refs)]
 return obs,(sum(x>obs for x in counts)+sum(x==obs for x in counts)/2)/len(counts),collections.Counter(map(str,counts))
