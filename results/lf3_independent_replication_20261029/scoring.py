"""Independent packet scalars and return bins; shared canonical graph only."""
from collections import Counter
from itertools import combinations,chain
import math
OPEN=(24,24,24,5,9,5,20,20,20)
EDGES=((0,4),(4,8),(8,16),(16,32),(32,64))
def flat(seq,size):
 c=Counter(seq);n=sum(c.values());return (size*sum(x*x for x in c.values())-n*n)/n if n else None

def midrank(values):
 groups={}
 for i,v in enumerate(values):groups.setdefault(v,[]).append(i)
 out=[0]*len(values);n=0
 for v in sorted(groups):
  g=groups[v];r=n+(len(g)-1)/2
  for i in g:out[i]=r
  n+=len(g)
 return out

def scalar(S,H):
 mask=[set(range(k)) for k in OPEN];both=[x.copy() for x in mask]
 for h in H:
  both[h['i']].update(range(h['start'],h['end']));both[h['j']].update(range(h['other_start'],h['other_end']))
 def letters(m):return (v for i,s in enumerate(S) for t,v in enumerate(s) if t not in m[i])
 def pairs(m):return ((s[t],s[t+1]) for i,s in enumerate(S) for t in range(len(s)-1) if t not in m[i] and t+1 not in m[i])
 body=[Counter(s[o:]) for s,o in zip(S,OPEN)];n=[len(s)-o for s,o in zip(S,OPEN)];N=sum(n)
 cross=math.fsum(2*(body[i][a]-n[i]/83)*(body[j][a]-n[j]/83) for i in range(9) for j in range(i+1,9) for a in range(83))
 e=midrank([sum(body[i][a] for i in range(0,9,2)) for a in range(83)]);w=midrank([sum(body[i][a] for i in range(1,9,2)) for a in range(83)])
 em=sum(e)/83;wm=sum(w)/83;den=math.sqrt(math.fsum((v-em)**2 for v in e)*math.fsum((v-wm)**2 for v in w))
 return {'flatness':flat(chain.from_iterable(S),83),'b':flat(letters(mask),83),'bc':flat(letters(both),83),'T_b':flat(pairs(mask),6806),'T_bc':flat(pairs(both),6806),'EW_b':math.fsum((a-em)*(b-wm) for a,b in zip(e,w))/den if den else None,'C6':83*cross/N,'doubles':sum(a==b for s in S for a,b in zip(s,s[1:]))}

def marginals(hits,opp):
 c=[sum(hits[a:b]) for a,b in EDGES];o=[sum(opp[a:b]) for a,b in EDGES];n=sum(c[:4])
 if not n or not all(o[:4]):return [None]*4
 x=[2.5,6.5,12.5,24.5];y=[math.log((v+.5)/t) for v,t in zip(c,o)];W=sum(o[:4]);xm=math.fsum(a*b for a,b in zip(x,o))/W;ym=math.fsum(a*b for a,b in zip(y,o))/W
 slope=math.fsum(o[i]*(x[i]-xm)*(y[i]-ym) for i in range(4))/math.fsum(o[i]*(x[i]-xm)**2 for i in range(4))
 plateau=sum(c[1:4])/sum(o[1:4]);near=sum(c[1:3])/sum(o[1:3]);early=c[0]/o[0]/plateau if plateau else None;far=c[3]/o[3]/near if near else None
 ratio=early/far if early is not None and far else ('+inf' if early and far==0 else None)
 return [c[0]/n,c[3]/n,slope,ratio]
