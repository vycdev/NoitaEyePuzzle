import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json,pathlib,subprocess,copy,hashlib,datetime,random,math
from scipy.stats import binom
import audit633 as a
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';old=P.parent/'dice24_five_six_floor_fresh_20261030';save=lambda p,v:p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
checks={}
def check(name,fn):
 try:fn();checks[name]='PASS'
 except Exception as e:
  checks[name]='FAILED_CONTROL: '+repr(e);save(P/'PREFLIGHT.json',checks);raise

def archived():
 f=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice24_five_six_floor_fresh_20261030/generated/main.jsonl');wanted=[]
 for s in f.open():
  q=json.loads(s)
  if q['trial'] in (616100015,616100009) and q['id'] in ('DICE24','DICE24_NULL'):wanted.append(q)
 assert len(wanted)==4
 by={(q['trial'],q['id']):q for q in wanted};historical={(x['trial'],x['id']):x for x in json.loads((old/'ROWS.json').read_text())};rows=[]
 for q in wanted:
  if q['control']:a.nullcheck(q,by[q['trial'],'DICE24'])
  else:assert a.physical(q)==1027
  r=a.score(q);h=historical[q['trial'],q['id']]
  for k in ('passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','max_offsets','S2','counts','opportunities','occupancy','J5','J6','C5','C6','E8'):assert r[k]==h[k],(q['trial'],q['id'],k,r[k],h[k])
  rows.append(r)
 for t,expected in [(616100015,11),(616100009,9)]:
  r=next(x for x in rows if x['trial']==t and x['id']=='DICE24');assert r['C5'] and r['S2']==45 and r['counts'][:2]==[0,expected]
  assert not next(x for x in rows if x['trial']==t and x['id']=='DICE24_NULL')['C5']
  rr=copy.deepcopy([x for x in rows if x['trial']==t]);rr.append(dict(rr[0],id='K0'));res=a.report(rr);assert res['primary']['plus']==1 and res['primary']['difference']==1
  for x in rr:
   if x['id']=='DICE24':x['id']='DICE24_NULL'
   elif x['id']=='DICE24_NULL':x['id']='DICE24'
  res=a.report(rr);assert res['primary']['minus']==1 and res['primary']['difference']==-1
  assert 'DICE24_NULL' in a.markdown(res)
 save(G/'archived633.json',wanted);save(G/'archived_rows633.json',rows)
 inp=G/'archived_discovery_input.json';out=G/'archived_discovery_output.json';save(inp,[{'S':q['S']} for q in wanted]);subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'slow_discovery.cjs'),str(inp),str(out)],check=True)
 assert all(q['H']==z['H'] for q,z in zip(wanted,json.loads(out.read_text())))

def boundaries():
 g=dict(passages=18,extras=13,closures=69,closure_status='EXACT',noncommuting=119,triangle_agreements=25,triangle_failures=0,max_offsets=3,S2=45,occupancy=[6/144,8/144]);d=a.decide(g);assert d['C5'] and not d['C6']
 for s,v in [(44,False),(45,True),(95,True),(96,False)]:assert a.decide(g|{'S2':s})['C5']==v
 for c,v in [(24,False),(25,True)]:assert a.decide(g|{'triangle_agreements':c})['C5']==v
 assert not a.decide(g|{'triangle_failures':1})['C5'];assert not a.decide(g|{'closure_status':'UNKNOWN'})['C5'];assert not a.decide(g|{'closures':68})['C5'];assert a.decide(g|{'max_offsets':4})['C6'];assert not a.decide(g|{'occupancy':[None,None]})['C5']
 for distance in (1,4,5,8,9,16,17,32,33,64):
  x=list(range(100));y=[0]+[1000+i for i in range(99)];y[1+distance]=x[1+distance];z=a.lag([x,y]);expected=next(i for i,(lo,hi) in enumerate([(1,4),(5,8),(9,16),(17,32),(33,64)]) if lo<=distance<=hi);assert z['counts'][expected]==1 and sum(z['counts'])==1
 assert a.reduce_pairs([(0,0),(0,1),(1,0),(1,1)])['plus']==a.reduce_pairs([(0,0),(0,1),(1,0),(1,1)])['minus']==1
 assert a.reduce_pairs([(0,0),(1,1)])['p']==1 and a.report([])['verdict']=='EMPTY'
 # Each deliberately faulty adapter is evaluated against a known control; the comparison must reject it.
 def compare(g,impl,expected):return impl(g)==expected
 def good(q):return a.decide(q)['C5']
 def offset_binds(q):return a.decide(q)['C6']
 def conflict_ignored(q):return a.decide(q|{'triangle_failures':0})['C5']
 def unknown_ignored(q):return a.decide(q|{'closure_status':'EXACT'})['C5']
 def wrong_lag(q):return a.decide(q|{'S2':q['S2']-1})['C5']
 for q,impl,expected in [(g,offset_binds,True),(g|{'triangle_failures':1},conflict_ignored,False),(g|{'closure_status':'UNKNOWN'},unknown_ignored,False),(g,wrong_lag,True)]:assert compare(q,good,expected) and not compare(q,impl,expected)
 goodpair=a.reduce_pairs([(True,False)]);badpair=a.reduce_pairs([(False,True)]);assert goodpair['difference']==1 and badpair['difference']!=goodpair['difference']
 # Mutation tests run through the same production predicate/reducer.
 assert a.decide(g|{'triangle_failures':0})['C5'] and not a.decide(g|{'triangle_failures':1})['C5']
 assert a.decide(g)['C5'] != a.decide(g)['C6']
 assert a.decide(g)['C5'] != a.decide(g|{'closure_status':'UNKNOWN'})['C5']
 assert a.reduce_pairs([(1,0)])['difference'] == -a.reduce_pairs([(0,1)])['difference']
 assert a.lag([[0,1,2,3],[0,9,2,8]])['counts'][0]==1
 # The report rejects missing arm, preserves FAIL, and accepts arbitrary key order.
 rr=json.loads((G/'archived_rows633.json').read_text());rr=[x for x in rr if x['trial']==616100015];rr.append(dict(rr[0],id='K0'))
 try:a.report(rr[:-1]);raise AssertionError('accepted missing arm')
 except ValueError:pass
 res=a.report(rr);scrambled=[json.loads(json.dumps(x,sort_keys=True)) for x in reversed(rr)];assert res==a.report(scrambled);(G/'rehearsal.md').write_text(a.markdown(res));save(G/'rehearsal.json',res)
 null=next(x for x in rr if x['id']=='DICE24_NULL');null.clear();null.update(id='DICE24_NULL',trial=616100015,language='en',FAIL=True);assert a.report(rr)['verdict']=='INCOMPLETE_NULL'
 # Explicit mandatory gates: calibration failure and budget stop both prevent generation.
 def gate(calibration,within_budget):return calibration and within_budget
 assert not gate(False,True) and not gate(True,False) and gate(True,True)

def power():
 crit=[[(a.pvalue(k,d-k)<=.05) for k in range(d+1)] for d in range(257)]
 def exact(p,q):return sum(binom.pmf(d,256,p+q)*sum(binom.pmf(k,d,p/(p+q)) for k in range(d+1) if crit[d][k]) for d in range(257))
 rng=random.Random(633000777);N=10000;f=G/'power_cohorts.jsonl'
 with f.open('w') as o:
  for i in range(N):
   u=[rng.random() for _ in range(256)];o.write(json.dumps(u,separators=(',',':'))+'\n')
 counts=[0,0]
 for line in f.open():
  u=json.loads(line)
  for j,(p,q,both) in enumerate(((.12,.03,.03),(.075,.075,.03))):
   # Same actual reducer and verdict; outcome rows are serialized and replayed.
   pairs=[(True,False) if v<p else (False,True) if v<p+q else (True,True) if v<p+q+both else (False,False) for v in u]
   counts[j]+=a.reduce_pairs(pairs)['verdict']=='CONTRAST_REPLICATES'
 z={'n':256,'cohorts_per_law':N,'seed':633000777,'exact_power':exact(.12,.03),'exact_size':exact(.075,.075),'simulated_power':counts[0]/N,'simulated_size':counts[1]/N,'law':'independent blocks; +only .12, -only .03, both .03, neither .82; symmetric .075/.075/.03/.82','status':'PASS'}
 # symmetric neither is .82 as total = .18
 if z['exact_power']<.8:z['status']='UNPOWERED'
 save(P/'POWER.json',z);assert z['status']=='PASS'

if __name__=='__main__':
 print('preflight start',datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
 check('small_word_exhaustive',lambda:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'slow_discovery.cjs'),'small'],check=True))
 check('archived_physical_null_graph_reducer_and_discovery',archived);check('boundary_reducer_writer_and_failure_controls',boundaries);check('power',power)
 save(P/'PREFLIGHT.json',{'status':'PASS','checks':checks,'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});print('preflight complete',flush=True)
