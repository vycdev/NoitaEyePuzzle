"""Independent implementation of step 155 and step 164 published definitions."""
import math
EDGES=((0,4),(4,8),(8,16),(16,32),(32,64))
def stats(c,o):
 n=sum(c[:4])
 if not n or not all(o[:4]):return [None]*4
 x=[2.5,6.5,12.5,24.5]; w=o[:4];y=[math.log((a+.5)/b) for a,b in zip(c,w)];xm=sum(a*b for a,b in zip(x,w))/sum(w);ym=sum(a*b for a,b in zip(y,w))/sum(w)
 slope=sum(z*(a-xm)*(b-ym) for z,a,b in zip(w,x,y))/sum(z*(a-xm)**2 for z,a in zip(w,x))
 plateau=sum(c[1:4])/sum(o[1:4]);near=sum(c[1:3])/sum(o[1:3]);early=c[0]/o[0]/plateau if plateau else None;flat=c[3]/o[3]/near if near else None
 ratio=early/flat if early is not None and flat else (math.inf if early and flat==0 else None)
 return [c[0]/n,c[3]/n,slope,ratio]
def runs(bodies):
 lengths=[]
 for i,a in enumerate(bodies):
  for b in bodies[i+1:]:
   end=min(len(a),len(b));d=next((t for t in range(end) if a[t]!=b[t]),end)
   if not 0<d<end:continue
   run=0
   for t in range(d+1,min(d+65,end)):
    if a[t]==b[t]:run+=1
    elif run:lengths.append(run);run=0
   if run:lengths.append(run)
 total=sum(lengths);return dict(Lmax=max(lengths,default=0),N4=sum(x>=4 for x in lengths),N8=sum(x>=8 for x in lengths),RF=sum(x for x in lengths if x>=2)/total if total else None)
def fixture():
 o=[144,144,288,576,1152]; early=stats([40,8,8,8,0],o);flat=stats([4,4,8,16,0],o)
 assert early[0]>flat[0] and early[2]<flat[2] and early[3]>flat[3]
 a=[0]+[1]+[2]*8+[3]*8;b=[0]+[9]+[2]*8+[4]*8;c=[0]+[9]+[2,4]*8
 clustered=runs([a,b]);isolated=runs([a,c]);assert clustered['Lmax']>isolated['Lmax'] and clustered['RF']>isolated['RF']
 assert stats([0,0,0,0,0],o)==[None]*4 and math.isinf(stats([1,1,0,0,0],o)[3])
 return {'early':early,'flat':flat,'clustered':clustered,'isolated':isolated,'status':'PASS'}
