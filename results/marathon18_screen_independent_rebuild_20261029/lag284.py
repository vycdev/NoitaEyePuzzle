#!/usr/bin/env python3
"""Two direct formulations of the 64 post-divergence equality counts."""
import itertools,math

def direct(bodies):
 c=[0]*64;o=[0]*64;runs=[]
 for a,b in itertools.combinations(bodies,2):
  d=0
  while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
  if d==0 or d==min(len(a),len(b)):continue
  run=0
  for k in range(1,65):
   p=d+k
   if p>=min(len(a),len(b)):break
   o[k-1]+=1
   if a[p]==b[p]:c[k-1]+=1;run+=1
   elif run:runs.append(run);run=0
  if run:runs.append(run)
 return c,o,runs

def independent(bodies):
 pairs=[]
 for i in range(len(bodies)):
  for j in range(i+1,len(bodies)):
   a,b=bodies[i],bodies[j]; n=min(len(a),len(b)); dif=[t for t in range(n) if a[t]!=b[t]]
   if not dif or dif[0]==0:continue
   pairs.append((a,b,dif[0],n))
 counts=[sum(int(a[d+k]==b[d+k]) for a,b,d,n in pairs if d+k<n) for k in range(1,65)]
 opportunities=[sum(d+k<n for a,b,d,n in pairs) for k in range(1,65)]
 runs=[]
 for a,b,d,n in pairs:
  bits=[a[x]==b[x] for x in range(d+1,min(n,d+65))]
  runs.extend(len(list(g)) for val,g in itertools.groupby(bits) if val)
 return counts,opportunities,runs

def stats(bodies):
 c,o,r=direct(bodies);c2,o2,r2=independent(bodies);assert c==c2 and o==o2 and sorted(r)==sorted(r2)
 bins=[(sum(c[x:y]),sum(o[x:y])) for x,y in ((0,4),(4,8),(8,16),(16,32),(32,64))]
 s=sum(x for x,_ in bins[:4]);early=sum(x for x,_ in bins[:2])
 return {'counts':c,'opportunities':o,'bins':bins,'S2':s,'E8_rational':[early,s] if s else None,'Lmax':max(r,default=0),'N4':sum(x>=4 for x in r),'N8':sum(x>=8 for x in r),'RF':sum(x for x in r if x>=2)/sum(r) if sum(r) else None,'any13':any(x>=13 for x in r)}

def test():
 seq=list(itertools.product(range(2),repeat=5))
 for a in seq:
  for b in seq:
   assert direct([a,b])==independent([a,b])
 assert stats([[0,0],[0,1]])['E8_rational'] is None
 assert stats([[0]+[0]*14,[0,1]+[0]*13])['Lmax']==13
if __name__=='__main__':test();print('PASS 1024 exhaustive binary pairs, zero denominator, length 13')
