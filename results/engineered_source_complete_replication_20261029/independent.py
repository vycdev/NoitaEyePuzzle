"""Brute interval selector, distinct from the streaming extension detector."""
from itertools import combinations
from detector import OPEN

def strip(a,b,oa,ob):
 out=[]
 for delta in range(-len(a)+1,len(b)):
  lo=max(oa,ob-delta,0,-delta); hi=min(len(a),len(b)-delta)
  for start in range(lo,hi-23):
   pairs=[]
   for stop in range(start+1,hi+1):
    pairs.append((a[stop-1],b[stop-1+delta]))
    if len({x for x,y in pairs})!=len(set(pairs)) or len({y for x,y in pairs})!=len(set(pairs)):break
   else:stop=hi+1
   end=stop-1
   if end-start<24:continue
   arrows=set(zip(a[start:end],b[start+delta:end+delta]))
   if start>lo:
    prev=(a[start-1],b[start-1+delta]); enlarged=arrows|{prev}
    if len({x for x,y in enlarged})==len(enlarged)==len({y for x,y in enlarged}):continue
   length=end-start; literal=sum(x==y for x,y in zip(a[start:end],b[start+delta:end+delta]))
   if length-len(arrows)<3 or literal*4>length:continue
   out.append((start,end,start+delta,end+delta,delta,length,length-len(arrows),len(arrows),literal,tuple(sorted(arrows))))
 return out

def recount(S):
 ans=[]
 for i,j in combinations(range(9),2):
  for row in strip(S[i],S[j],OPEN[i],OPEN[j]): ans.append((i,j,*row))
 return sorted(ans)

def records(H):
 return sorted((h['i'],h['j'],h['start'],h['end'],h['other_start'],h['other_end'],h['offset'],h['length'],h['strength'],h['distinct'],h['literal_equalities'],tuple(tuple(p) for p in h['arrows'])) for h in H)
