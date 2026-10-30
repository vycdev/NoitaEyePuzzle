import census as c, json, time, collections
c.stamp('census_before');start=time.monotonic();tids,packets=c.load(); rows=[]
for n,t in enumerate(tids):
 for a in c.ARMS:
  p=packets[t,a];r=c.measure(p);assert c.lags2(p['S'])==(r['lag_hits'],r['lag_opportunities']);rows.append(r)
 if (n+1)%64==0:print('blocks',n+1,'seconds',round(time.monotonic()-start,1),flush=True)
assert len(rows)==1536
c.put(c.G/'rows.json',rows); tables=c.writer(rows,c.G/'census'); assert tables['status']=='SUCCESS'
boot=c.bootstrap(rows);c.put(c.G/'bootstrap.json',boot);c.stamp('census_numerical_checkpoint');print('DONE seconds',round(time.monotonic()-start,1),flush=True)
