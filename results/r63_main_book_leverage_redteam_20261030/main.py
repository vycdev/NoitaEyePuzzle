import census as c,validate as v,collections,json,time,datetime
c.stamp('main_before');start=time.monotonic();assert json.load(open(c.D/'PILOT.json'))['status']=='PASS' and json.load(open(c.D/'PILOT_EXTRA.json'))['status']=='PASS'
tids,ps=c.load();rows=[];mismatch=[]
for i,t in enumerate(tids):
 for arm in c.ARMS:
  p=ps[t,arm];r=c.measure(p);h,o=c.lags2(p['S'])
  if (h,o)!=(r['lag_hits'],r['lag_opportunities']):mismatch.append([t,arm,'lag'])
  g=v.graph2(p['S'],p['H'])
  for name,value in g.items():
   if r[name]!=value:mismatch.append([t,arm,name,r[name],value])
  rows.append(r)
 if (i+1)%512==0:
  c.stamp('main_blocks_'+str(i+1));print('blocks',i+1,'seconds',round(time.monotonic()-start,1),flush=True)
  if (datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-30T11:01:17+00:00')).total_seconds()>6000:raise TimeoutError('delivery reserve reached')
assert not mismatch and len(rows)==12288
c.put(c.G/'rows.json',rows);tab=c.writer(rows,c.G/'census');boot=c.bootstrap(rows);c.put(c.G/'bootstrap.json',boot)
composition={}
for a in c.ARMS:
 x=[r for r in rows if r['id']==a];composition[a]={'n':len(x),'J5':sum(r['J5'] is True for r in x),'C5':sum(r['C5'] is True for r in x),'undefined':sum(r['J5'] is None or r['C5'] is None for r in x),'S2_sum':sum(r['S2'] for r in x),'S2_range':[min(r['S2'] for r in x),max(r['S2'] for r in x)],'E8_sum':sum(sum(r['lag_hits'][:8]) for r in x),'early_gate':sum(sum(r['lag_hits'][:4])*144<=6*sum(r['lag_opportunities'][:4]) for r in x),'next_gate':sum(sum(r['lag_hits'][4:8])*144>=8*sum(r['lag_opportunities'][4:8]) for r in x),'S2_gate':sum(45<=r['S2']<=95 for r in x),'zero_doubles':sum(r['doubles']==0 for r in x)}
c.put(c.D/'COMPOSITION.json',composition);c.put(c.D/'TABLES.json',tab);c.put(c.D/'BOOTSTRAP.json',boot);(c.D/'TABLE.md').write_text((c.G/'census/table.md').read_text())
c.put(c.D/'MAIN.json',{'status':'PASS','blocks':len(tids),'carriers':len(rows),'independent_full_lag_opportunity_and_graph_recount':len(rows),'elapsed':time.monotonic()-start,'saved_before_archive_comparison':True,'bootstrap_seed':67120261030,'bootstrap_draws':2000})
c.stamp('main_checkpoint');print('main PASS',composition,flush=True)
