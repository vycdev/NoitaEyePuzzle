from run364 import *
clock('before supplemental fresh distance toy');n=7;S=[1,2,3,4,5,6,0];r=[0,2];rng=random.Random(364000040)
t=list(range(n));rng.shuffle(t)
for _ in range(1000):
 sites=rng.sample(range(n),5);bad=list(range(n))
 for x,y in zip(sites,sites[1:]+sites[:1]):bad[x]=y
 u=[S[bad[i]] for i in range(n)]
 if all(u[x]!=r[1] for x in r):break
else:raise AssertionError('no sample')
k=dict(D=t,r=r,S=S,U=[S[:],u]);p=dict(N=n,A=2,m=2,cell='generic-toy',known=[])
for _ in range(2):
 pt=[rng.randrange(2) for _ in range(5)];p['known'].append(dict(pt=pt,ct=encrypt(k,pt)))
f=fixed(k,{0},True);c=Compact(p,'F2',30,f);z=c.solve();stats=c.stats();c.s.delete();assert z['status']=='UNSAT' and distance(bad)==4
save('DISTANCE_TOY.json',dict(status=z['status'],distance=4,limit=2,unknown_labels=[0],coordinate_change=True,stats=stats,timing='supplemental check after main started'));clock('checkpoint supplemental fresh distance toy')
