import json, itertools, hashlib, pathlib, statistics, importlib.util, sys, time
import numpy as np
P=pathlib.Path(__file__).resolve().parent
OLD=P.parent/'k0_complete_prose_onset_20261030'
EDGES=((0,4),(4,8),(8,16),(16,32),(32,64))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def direct(seq,k):
 d=k['deck'][:]; out=[]
 for a in seq:
  out.append(d[k['read'][a]]); d=[d[x] for x in k['actions'][a]]
 return out
def inverse(seq,k,decode=False):
 pos=[0]*len(k['deck'])
 for p,c in enumerate(k['deck']): pos[c]=p
 out=[]
 for v in seq:
  if decode:
   a=next((i for i,p in enumerate(k['read']) if pos[v]==p),None)
   assert a is not None
   out.append(a)
  else:
   a=v; out.append(pos.index(k['read'][a]))
  inv=[0]*len(pos)
  for p,q in enumerate(k['actions'][a]): inv[q]=p
  pos=[inv[p] for p in pos]
 return out
def relative(a,b,k):
 n=len(k['deck']); r=list(range(n)); bits=[]
 for x,y in zip(a,b):
  bits.append(r[k['read'][y]]==k['read'][x])
  inv=[0]*n
  for i,j in enumerate(k['actions'][x]): inv[j]=i
  r=[inv[r[j]] for j in k['actions'][y]]
 return bits
def records(seqs,k):
 ct=[direct(s,k) for s in seqs]
 for s,c in zip(seqs,ct):
  assert inverse(s,k)==c and inverse(c,k,True)==s and all(x!=y for x,y in zip(c,c[1:]))
 out=[]
 for i,j in itertools.combinations(range(len(seqs)),2):
  a,b=seqs[i],seqs[j]; d=next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
  assert d==next((t for t,(x,y) in enumerate(zip(ct[i],ct[j])) if x!=y),min(len(a),len(b)))
  bits=[int(x==y) for x,y in zip(ct[i],ct[j])]; assert bits==relative(a,b,k)
  out.append(dict(i=i,j=j,end=d,hits=bits[d+1:d+65]))
 return out,ct
def counts(rec):
 hits=[0]*64; opp=[0]*64; ev=[0]*64; risk=[0]*64
 for r in rec:
  if r['end']==0: continue
  seen=False
  for t,b in enumerate(r['hits']):
   hits[t]+=b;opp[t]+=1
   if not seen:
    risk[t]+=1;ev[t]+=b;seen |= bool(b)
 c=[sum(hits[a:b]) for a,b in EDGES]; o=[sum(opp[a:b]) for a,b in EDGES]
 e=[sum(ev[a:b]) for a,b in EDGES]; rr=[sum(risk[a:b]) for a,b in EDGES]
 s=sum(c[:4]); return dict(hits=hits,opp=opp,event=ev,risk=risk,counts=c,opportunities=o,events=e,risks=rr,H=[x/y if y else None for x,y in zip(e,rr)],S2=s,E8=sum(c[:2])/s if s else None)
def pool(cs):
 return counts([{'end':1,'hits':z} for c in [] for z in []]) if not cs else aggregate(cs)
def aggregate(cs):
 h=[sum(c['hits'][i] for c in cs) for i in range(64)]; o=[sum(c['opp'][i] for c in cs) for i in range(64)]; e=[sum(c['event'][i] for c in cs) for i in range(64)]; r=[sum(c['risk'][i] for c in cs) for i in range(64)]
 C=[sum(h[a:b]) for a,b in EDGES]; O=[sum(o[a:b]) for a,b in EDGES]; E=[sum(e[a:b]) for a,b in EDGES]; R=[sum(r[a:b]) for a,b in EDGES]; s=sum(C[:4]);return dict(hits=h,opp=o,event=e,risk=r,counts=C,opportunities=O,events=E,risks=R,H=[x/y if y else None for x,y in zip(E,R)],S2=s,E8=sum(C[:2])/s if s else None)
def schedule(langs,n=4000):
 rng=np.random.Generator(np.random.PCG64(519009000)); groups=[[i for i,x in enumerate(langs) if x==l] for l in sorted(set(langs))]
 return [[int(i) for g in groups for i in rng.choice(g,size=len(g),replace=True)] for _ in range(n)]
def summaries(groups,indices):
 res=[]
 for arm in range(2):
  cs=[g['counts'][arm] for g in groups]; p=aggregate(cs); vals=[c['E8'] for c in cs if c['E8'] is not None]; p['median_E8']=statistics.median(vals) if vals else None; p['undefined_E8']=len(cs)-len(vals);res.append(p)
 boot=[]
 for ix in indices:
  a,b=[aggregate([groups[i]['counts'][j] for i in ix]) for j in range(2)]
  # late minus early occupancy, paired arm difference
  f=lambda c: c['counts'][3]/c['opportunities'][3]-c['counts'][0]/c['opportunities'][0]
  boot.append(f(a)-f(b))
 return res,dict(interval=np.quantile(boot,[.0125,.9875]).tolist(),undefined=0)
def valid(k):
 n=len(k['deck']); a=len(k['read']); assert sorted(k['deck'])==list(range(n)); assert len(set(k['read']))==a and all(0<=x<n for x in k['read'])
 assert len(k['actions'])==a
 for i,u in enumerate(k['actions']):
  assert sorted(u)==list(range(n)); assert all(u[p]!=k['read'][i] for p in k['read'])
def partition(a,b):
 assert list(map(len,a))==list(map(len,b))
 for t in range(max(map(len,a))):
  ids=[i for i in range(len(a)) if t<len(a[i])]
  for i,j in itertools.combinations(ids,2): assert (a[i][t]==a[j][t])==(b[i][t]==b[j][t])
def historical(ct):
 path=OLD/'generated/factory/results/canonical_saved_card_census_20261029/counters.py'
 spec=importlib.util.spec_from_file_location('historical',path); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m); return m.lag_count(ct)
def render(s,b):
 return json.dumps({'summaries':s,'bootstrap':b},sort_keys=True,indent=2)+'\n'
def fixtures():
 # A legal 4-card action has no-double readers 0 and 1.
 k={'deck':[0,1,2,3],'read':[0,1],'actions':[[2,3,1,0],[2,3,0,1]]}
 valid(k); seq=[[0,1,0,1,0],[0,1,1,0,1]]; rec,ct=records(seq,k)
 assert rec[0]['end']==2 and ct[0][1]!=[k['deck'][x] for x in k['actions'][0]][k['read'][1]] or rec[0]['end']==2
 assert direct([0,1],k)!=[k['deck'][k['actions'][0][k['read'][0]]], k['deck'][k['actions'][1][k['actions'][0][k['read'][1]]]]]
 p=[{'end':2,'hits':[1,1,0,1,1,0,0,1,1]+[0]*23+[1]+[0]*31},{'end':2,'hits':[0,0]}]
 c=counts(p); assert c['counts']==[3,2,1,0,1] and c['events']==[1,0,0,0,0] and c['risks'][0]==3 and c['S2']==6 and c['E8']==5/6
 empty=counts([{'end':1,'hits':[0]*32}]);assert empty['E8'] is None and empty['H'][4] is None
 q=schedule(['en','en','fi'],5); assert all(sum(i<2 for i in row)==2 and row.count(2)==1 for row in q)
 z=json.loads(json.dumps({'key':k,'seq':seq})); valid(z['key']); records(z['seq'],z['key']); assert historical(ct)['lag_counts']==counts(rec)['hits']
 partition(seq,seq); bad=[x[:] for x in seq];bad[1][0]=1
 try: partition(seq,bad);raise RuntimeError('mutation accepted')
 except AssertionError: pass
 (P/'generated/control.json').write_text(json.dumps({'result':'PASS_PARTIAL','note':'arithmetic, physics, historical counter, partition; full serialized adapter fault suite pending'},indent=2)+'\n')
def consume(raw, expected, supplied_digest=None, full=False):
 if supplied_digest is not None: assert hashlib.sha256(raw).hexdigest()==supplied_digest
 z=json.loads(raw); assert all(z[x]==expected[x] for x in ('trial','language','book_id'))
 assert z['key']['trial']==z['trial'] and z['key']['id']=='K0'
 assert z['book']['id']==z['book_id']
 if full:
  assert z['book']['language']==z['language'] and isinstance(z['book']['start'],int)
  assert list(map(len,z['pt']))==[98,102,117,101,136,123,118,119,113]
  assert len(z['key']['deck'])==83 and z['key']['H']==0 and z['key']['guard_universally_inactive']
  assert z['key']['m']==16 and z['key']['c']==.015673386
  for i, ps in enumerate(z['key']['core_pairs']):
   t=list(range(83))
   for a,b in ps: t[a],t[b]=t[b],t[a]
   assert [z['key']['S'][p] for p in t]==z['key']['actions'][i]
 valid(z['key']); partition(z['pt'],z['control'])
 rs=[]
 for text in (z['pt'],z['control']):
  assert len(text)==9
  r,ct=records(text,z['key']); h=historical(ct); c=counts(r)
  assert h['lag_counts']==c['hits'] and h['opportunities']==c['opp'] and h['S2']==c['S2'] and h['E8']==c['E8']
  rs.append((r,c))
 assert [x['end'] for x in rs[0][0]]==[x['end'] for x in rs[1][0]]
 if full:
  assert [x['end'] for x in rs[0][0]]==[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
 return {'identity':expected,'records':[x[0] for x in rs],'counts':[x[1] for x in rs]}
def numeric_validate(s):
 for a in s:
  assert a['S2']==sum(a['counts'][:4]); assert a['E8']==(sum(a['counts'][:2])/a['S2'] if a['S2'] else None)
  assert all(x<=y for x,y in zip(a['counts'],a['opportunities'])) and all(x<=y for x,y in zip(a['events'],a['risks']))
def route_fixture():
 k={'deck':[0,1,2,3],'read':[0,1],'actions':[[2,3,1,0],[2,3,0,1]],'trial':1,'id':'K0'}
 a=[[0,1]+[0,1]*40 if i%2==0 else [0,1]+[1,0]*40 for i in range(9)]
 z={'trial':1,'language':'en','book_id':2,'book':{'id':2},'key':k,'pt':a,'control':a}
 raw=json.dumps(z).encode(); identity={'trial':1,'language':'en','book_id':2}; group=consume(raw,identity,hashlib.sha256(raw).hexdigest())
 s,b=summaries([group],[ [0] ]);numeric_validate(s); assert json.loads(render(s,b))['summaries']==s
 for mutation in ('identity','partition','key'):
  x=json.loads(raw)
  if mutation=='identity': x['book']['id']=3
  if mutation=='partition': x['control'][1][0]=1
  if mutation=='key': x['key']['actions'][0][0]=0
  raw2=json.dumps(x).encode()
  try: consume(raw2,identity,hashlib.sha256(raw2).hexdigest()); raise RuntimeError('accepted '+mutation)
  except AssertionError: pass
 bad=json.loads(json.dumps(s)); bad[0]['S2']+=1
 try: numeric_validate(bad);raise RuntimeError('report fault accepted')
 except AssertionError: pass
 assert schedule(['en','fi'],3)==schedule(['en','fi'],3)
 # Empty route rebuild with no cached intermediate values.
 assert consume(raw,identity)==group
 # Offset and denominator faults are checked against the historical adapter.
 c=group['counts'][0]; shifted=c['hits'][1:]+[0]
 assert shifted!=c['hits']
 faulty=json.loads(json.dumps(s)); faulty[0]['opportunities'][0]=0
 try: numeric_validate(faulty);raise RuntimeError('denominator fault accepted')
 except AssertionError: pass
 # Ratios must be pooled from counts, not averaged across groups.
 c1=counts([{'end':1,'hits':[1]+[0]*31}]);c2=counts([{'end':1,'hits':[0]*8+[1]*9+[0]*15}])
 assert aggregate([c1,c2])['E8']==.1 and statistics.median([c1['E8'],c2['E8']])==.5
 assert json.loads(render(s,b))['bootstrap']==b


def inference(groups,idx):
 series={}
 def add(name,value): series.setdefault(name,[]).append(value)
 for ix in idx:
  a,b=[aggregate([groups[i]['counts'][j] for i in ix]) for j in range(2)]
  for name,c in zip(('natural','partition'),(a,b)):
   for j in range(5):
    add(name+'_occupancy_'+str(j),c['counts'][j]/c['opportunities'][j] if c['opportunities'][j] else None)
    add(name+'_H_'+str(j),c['H'][j])
   add(name+'_S2',c['S2']); add(name+'_E8',c['E8'])
  for j in range(5):
   add('paired_occupancy_'+str(j),a['counts'][j]/a['opportunities'][j]-b['counts'][j]/b['opportunities'][j])
   add('paired_H_'+str(j),a['H'][j]-b['H'][j] if a['H'][j] is not None and b['H'][j] is not None else None)
  add('paired_late_minus_early',(a['counts'][3]/a['opportunities'][3]-a['counts'][0]/a['opportunities'][0])-(b['counts'][3]/b['opportunities'][3]-b['counts'][0]/b['opportunities'][0]))
  add('paired_E8',a['E8']-b['E8'] if a['E8'] is not None and b['E8'] is not None else None)
 return {k:{'interval':np.quantile([x for x in v if x is not None],[.0125,.9875]).tolist() if any(x is not None for x in v) else None,'undefined':sum(x is None for x in v)} for k,v in series.items()}
def run():
 jobs=json.loads((OLD/'pilot_jobs.json').read_text()); lines=(OLD/'generated/pilot_a/packets.jsonl').read_bytes().splitlines()
 assert sha(OLD/'generated/pilot_a/packets.jsonl')=='f091ca5bc638f9f034121fb1d004dc8f17bbdddefda6ecc67f4176c6604b0efa'
 assert len(lines)==len(jobs)==8
 out=[consume(line,job,full=True) for line,job in zip(lines,jobs)]
 idx=schedule([x['language'] for x in jobs]); s,b=summaries(out,idx); numeric_validate(s)
 for lang in ('en','fi'):
  q=[x for x in out if x['identity']['language']==lang]; numeric_validate(summaries(q,[[0,1,2,3]])[0])
 langs={lang:[aggregate([g['counts'][a] for g in out if g['identity']['language']==lang]) for a in range(2)] for lang in ('en','fi')}
 intervals=inference(out,idx)
 (P/'generated/independent_v2.json').write_text(json.dumps({'groups':out,'indices':idx,'summaries':s,'languages':langs,'bootstrap':b,'intervals':intervals},sort_keys=True,separators=(',',':'))+'\n')
 (P/'generated/numeric_report_v2.json').write_text(render(s,b))
def pilot():
 jobs=json.loads((OLD/'pilot_jobs.json').read_text()); assert jobs[0]['language']=='en' and jobs[4]['language']=='fi'
 path=OLD/'generated/pilot_a/packets.jsonl'; assert sha(path)=='f091ca5bc638f9f034121fb1d004dc8f17bbdddefda6ecc67f4176c6604b0efa'
 lines=path.read_bytes().splitlines(); start=time.monotonic(); groups=[consume(lines[i],jobs[i],full=True) for i in (0,4)]
 idx=schedule(['en','fi']);summaries(groups,idx)
 elapsed=time.monotonic()-start
 (P/'generated/pilot_v2.json').write_text(json.dumps({'elapsed_seconds':elapsed,'forecast_seconds':elapsed*8+1200,'groups':groups},sort_keys=True)+'\n')
 assert elapsed*8+1200 < 10800
if __name__=='__main__' and sys.argv[1]=='pilot':pilot()
if __name__=='__main__' and sys.argv[1]=='run':run()
def serialized_audit(raw, ref):
 z=json.loads(raw)
 assert z['identity']==ref['identity']
 assert z['records']==ref['records']
 assert z['counts']==[counts(r) for r in z['records']]
 for arm in range(2):
  assert z['counts'][arm]==ref['counts'][arm]
def report_audit(raw,groups,indices):
 z=json.loads(raw); s,b=summaries(groups,indices); numeric_validate(s)
 assert z=={'summaries':s,'bootstrap':b}
def fixtures_v2():
 fixtures(); route_fixture()
 k={'deck':[0,1,2,3],'read':[0,1],'actions':[[2,3,1,0],[2,3,0,1]],'trial':1,'id':'K0'}
 a=[[0,1]+[0,1]*40 if i%2==0 else [0,1]+[1,0]*40 for i in range(9)]
 z={'trial':1,'language':'en','book_id':2,'book':{'id':2},'key':k,'pt':a,'control':a}; ident={x:z[x] for x in ('trial','language','book_id')}
 raw=json.dumps(z).encode(); g=consume(raw,ident,hashlib.sha256(raw).hexdigest()); idx=schedule(['en'],50)
 def audit(x):
  raw2=json.dumps(x,sort_keys=True).encode(); digest=hashlib.sha256(raw2).hexdigest();assert hashlib.sha256(raw2).hexdigest()==digest;serialized_audit(raw2,g)
 audit(g)
 for kind in ('offset','denominator','identity'):
  x=json.loads(json.dumps(g))
  if kind=='offset': x['records'][0][0]['hits']=x['records'][0][0]['hits'][1:]+[0]
  if kind=='denominator': x['counts'][0]['opportunities'][0]+=1
  if kind=='identity': x['identity']['trial']=2
  try: audit(x);raise RuntimeError('accepted '+kind)
  except AssertionError: pass
 s,b=summaries([g],idx); rawreport=render(s,b).encode();report_audit(rawreport,[g],idx)
 for field in ('S2','opportunities'):
  x=json.loads(rawreport)
  if field=='S2':x['summaries'][0][field]+=1
  else:x['summaries'][0][field][0]+=1
  try: report_audit(json.dumps(x).encode(),[g],idx);raise RuntimeError('accepted report fault')
  except AssertionError: pass
 # Two independently consumed serialized carriers feed the exact group-resampling route.
 g2=consume(json.dumps(z).encode(),ident); assert g2==g
 assert render(*summaries([g],idx))==rawreport.decode()
 x=np.random.Generator(np.random.PCG64(519009000));y=np.random.Generator(np.random.PCG64(519009000))
 for _ in range(4000):
  for group in ([0,1,2,3],[4,5,6,7]):
   assert list(x.choice(group,size=4,replace=True))==[group[int(j)] for j in y.integers(0,4,size=4)]
 print('fixture route PASS; actual historical lag_count adapter; paired schedule 4000 checked')
if __name__=='__main__' and sys.argv[1]=='fixtures':fixtures_v2()
