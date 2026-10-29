"""Independent rescore of frequency and all lag rows from ciphertext."""
from collections import Counter
from math import sqrt
OPEN=(24,24,24,5,9,5,20,20,20)
def flat(xs,n):
 c=Counter(xs);z=sum(c.values());return (n*sum(v*v for v in c.values())-z*z)/z
def ranks(xs):
 order=sorted(range(len(xs)),key=lambda i:xs[i]);r=[0]*len(xs);i=0
 while i<len(xs):
  j=i+1
  while j<len(xs) and xs[order[i]]==xs[order[j]]:j+=1
  for k in order[i:j]:r[k]=(i+j-1)/2
  i=j
 return r
def recount(S,H):
 mask=[set(range(x)) for x in OPEN];both=[set(m) for m in mask]
 for h in H:
  both[h['i']].update(range(h['start'],h['end']));both[h['j']].update(range(h['other_start'],h['other_end']))
 def vals(m):return [a for i,s in enumerate(S) for j,a in enumerate(s) if j not in m[i]]
 def pairs(m):return [(s[j],s[j+1]) for i,s in enumerate(S) for j in range(len(s)-1) if j not in m[i] and j+1 not in m[i]]
 e=Counter(a for i,s in enumerate(S) if i%2==0 for j,a in enumerate(s) if j not in mask[i]);w=Counter(a for i,s in enumerate(S) if i%2 for j,a in enumerate(s) if j not in mask[i]);x=ranks([e[j] for j in range(83)]);y=ranks([w[j] for j in range(83)]);xm=sum(x)/83;ym=sum(y)/83
 rho=sum((a-xm)*(b-ym) for a,b in zip(x,y))/sqrt(sum((a-xm)**2 for a in x)*sum((b-ym)**2 for b in y))
 return {'flatness':flat([v for s in S for v in s],83),'b':flat(vals(mask),83),'bc':flat(vals(both),83),'T_b':flat(pairs(mask),83*82),'T_bc':flat(pairs(both),83*82),'EW_b':rho,'doubles':sum(a==b for s in S for a,b in zip(s,s[1:]))}
def lag_counts(S):
 lag=[0]*64;opp=[0]*64
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j];d=0;n=min(len(a),len(b))
   while d<n and a[d]==b[d]:d+=1
   if d==0 or d==n:continue
   for pos in range(d+1,min(n,d+65)):
    t=pos-d-1;opp[t]+=1;lag[t]+=a[pos]==b[pos]
 return lag,opp
def cross6(S):
 cs=[Counter(s[o:]) for s,o in zip(S,OPEN)];lengths=[sum(c.values()) for c in cs];n=sum(lengths)
 return sum(166*(cs[i][a]-lengths[i]/83)*(cs[j][a]-lengths[j]/83) for i in range(len(S)) for j in range(i+1,len(S)) for a in range(83))/n
