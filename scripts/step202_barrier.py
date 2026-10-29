import collections,datetime,itertools,json,pathlib,sys,time
import step202_counter as d
P=pathlib.Path('results/self_window_complete_screen_20261029'); t=time.monotonic(); checks=0
for n in range(4,9):
 for a in itertools.product(range(2),repeat=n):
  for b in itertools.product(range(2),repeat=n):
   for cut in (0,1):
    assert sorted(d.windows(a,b,cut,cut,minlen=4))==d.fast_windows(a,b,cut,cut,minlen=4);checks+=1
  for lag in range(1,n):
   assert sorted(d.windows(a,a,0,0,lag,minlen=4))==d.fast_windows(a,a,0,0,lag,minlen=4);checks+=1
p=[i*3%83 for i in range(23)]+[3,6,9,12,15,18,21];a=[(i*19+7)%83 for i in range(105)];a[20:50]=p;a[60:90]=[(x+30)%83 for x in p];a[19]=a[50]=0;a[59]=a[90]=31
witness=[]
for bridge,expected in [(None,'wholly'),(p[2:28],'partly'),(p,'fully')]:
 bodies=[a]+([] if bridge is None else [[(x+55)%83 for x in bridge]])
 out=d.fast_scan(bodies,d.cuts_for(bodies));w=next(w for w in out if w[1:4]==(40,20,60)); cls='wholly' if w[7]==0 else 'fully' if w[7]==w[4] else 'partly';assert cls==expected; witness.append({'class':cls,'window':w,'cuts':d.cuts_for(bodies)})
assert (a[19],a[59],a[50],a[90])==(0,31,0,31)
# Old fixtures: left extension and insufficient bridge strength.
oldp=[i*3%83 for i in range(23)]+[3,6,9]; old=[(i*17+2)%83 for i in range(100)];old[25:51]=oldp;old[60:86]=[(x+30)%83 for x in oldp]; assert (24,59,27,3,0) in d.fast_windows(old,old,0,0,35)
over=[(i*11+3)%83 for i in range(72)];over[10:22]=[0,1,2,3,4,5,6,7,8,0,1,2]
for i in range(12,38):over[10+i]=(over[10+i-12]+30)%83
assert (9,21,27,6,0) in d.fast_windows(over,over,0,0,12)
oldpat=[(i*7+1)%83 for i in range(26)]+[8,15,22,29];assert len(oldpat[2:28])-len(set(oldpat[2:28]))==1
plants=controls=0
for seed in range(32):
 pat=[(i*7+seed)%83 for i in range(23)]+[(7+seed)%83,(14+seed)%83,(21+seed)%83]; body=[(i*13+seed)%83 for i in range(100)];body[25:51]=pat;body[60:86]=[(x+30)%83 for x in pat];other=[[((j+20)*5)%83]*100 for j in range(8)]; b=[body]+other;c=[body.copy()]+[x.copy() for x in other];c[0][60:86]=reversed(c[0][60:86]);cuts=d.cuts_for(b);assert cuts==d.cuts_for(c)
 assert all(collections.Counter(x)==collections.Counter(y) for x,y in zip(b,c));assert all(x[:25]==y[:25] and x[86:]==y[86:] for x,y in zip(b,c))
 for i in range(9):
  for j in range(i+1,9):assert d.fast_windows(b[i],b[j],cuts[i],cuts[j])==d.fast_windows(c[i],c[j],cuts[i],cuts[j])
 plants+=any(w[0]==0 and w[1]==35 and w[4]>=26 and w[7]==0 for w in d.fast_scan(b,cuts));controls+=any(w[0]==0 and w[1]==35 and w[4]>=26 and w[7]==0 for w in d.fast_scan(c,cuts))
assert (plants,controls)==(32,0)
r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seconds':time.monotonic()-t,'exhaustive':checks,'graph_witnesses':witness,'plants':plants,'disruptions':controls,'cross_graph_preservation':32,'status':'partial: additional boundary, rehearsal and historical comparisons required'}
(P/'BARRIER_PARTIAL.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r),flush=True)
