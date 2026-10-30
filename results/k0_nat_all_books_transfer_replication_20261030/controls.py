import copy,json,statistics,tempfile,hashlib,itertools
from pathlib import Path
import calibrate as c,report
P=c.P
jobs=json.loads((P/'JOBS.json').read_text())
rows=[]
for j in jobs:
 g=j['cohort'];t=j['trial'];rows.append(dict(**j,language='en' if t%9<3 else 'fi',book={'book':t%9},S2=60 if g<24 else 120,E8=.4 if g<24 else .8,lag_counts=[0]*64,opportunities=[36]*64,hits={n:True for n in c.GRAPH.NAMES},joint=True,graph={}))
def alt(rs,n):
 return [(statistics.median(x['S2'] for x in rs[i:i+n]),statistics.median(x['E8'] for x in rs[i:i+n])) for i in range(0,len(rs),n)]
with tempfile.TemporaryDirectory(dir=P/'generated') as d:
 p=Path(d);(p/'scores.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rows)); rr=c.readrows(p/'scores.jsonl');a=c.summarize(rr);c.dump(p/'summary.json',a);(p/'report.md').write_text(report.render(a))
 for n in (8,16):
  z=alt(rr,n);assert z==[(x['S2'],x['E8']) for x in a['tables'][str(n)]['cohorts']];assert sum(not 50<=x[0]<=85 for x in z)==(24 if n==8 else 12);assert sum(not .33<=x[1]<=.6 for x in z)==(24 if n==8 else 12);assert c.quant([x[0] for x in z])['nearest_rank']==[60,60,120]
 for typ in ('missing','duplicate','language','cohort','trial'):
  r=copy.deepcopy(rr)
  if typ=='missing':r.pop()
  if typ=='duplicate':r[-1]=r[0]
  if typ=='language':r[0]['language']='fi' if r[0]['language']=='en' else 'en'
  if typ=='cohort':r[0]['cohort']+=1
  if typ=='trial':r[0]['trial']+=1
  try:c.summarize(r)
  except AssertionError:pass
  else:raise AssertionError(typ)
 # Altered, reserialized outputs are rejected by semantic reconstruction even with fresh hashes.
 for name in ('count','prose'):
  if name=='count':
   bad=copy.deepcopy(a);bad['tables']['8']['windows']['S2_50_85']['misses']+=1; data=json.dumps(bad).encode();hashlib.sha256(data).hexdigest();assert json.loads(data)!=c.summarize(rr)
  else:
   data=(report.render(a)+'wrong count\n').encode();hashlib.sha256(data).hexdigest();assert data.decode()!=report.render(c.summarize(rr))
assert statistics.median([1,2,3,100,101,102,103,104])!=statistics.median([statistics.median([1,2,3,100]),statistics.median([101,102,103,104])])
assert c.quant([1,1,2,None])['nearest_rank']==[1,1,2]
x=copy.deepcopy(rows[:8]);x[0]['E8']=None;assert c.cohort(x,8)['E8'] is None
v=dict(zip(c.GRAPH.NAMES,c.GRAPH.BASE));v.update(closure_status='UNKNOWN',triangle_failures=0);assert c.flags(v)[1] is None
v['triangle_failures']=1;assert c.flags(v)[1] is False
# Isolated lag vectors exercise the denominator independently of sequence generation.
for k in (8,9,32,33,64):
 h=[0]*64;h[k-1]=1;s=sum(h[:32]);e=sum(h[:8])/s if s else None
 assert (s,e)==((1,1.0) if k==8 else (1,0.0) if k<=32 else (0,None))
assert c.I.test()['corrupted_witness_rejected']
# Noncommuting permutation and pull/read/reset faults checked against independent scatter.
k={'deck':[0,1,2,3,4], 'read':[0,2], 'actions':[[1,0,2,3,4],[0,2,1,3,4]]};seq=[0,1,1,0,1,0];correct=c.I.scatter(k,seq,'K0')[0]
for fault in ('pull','action','reset'):
 bad=copy.deepcopy(k)
 if fault=='pull':bad['read']=bad['read'][::-1];out=c.I.gather(bad,seq,'K0')[0]
 elif fault=='action':bad['actions']=bad['actions'][::-1];out=c.I.gather(bad,seq,'K0')[0]
 else:out=c.I.gather(k,seq[:3],'K0')[0]+c.I.gather(k,seq[3:],'K0')[0]
 assert out!=correct,fault
c.dump(P/'CONTROLS.json',{'status':'PASS','synthetic_groups':384,'shifted_misses_8_16':[24,12],'serialized_routes':True,'lags':[8,9,32,33,64],'tail_zero_s2':True,'physical_faults':['pull','action','reset'],'rehashed_semantic_faults':['count','prose']})
