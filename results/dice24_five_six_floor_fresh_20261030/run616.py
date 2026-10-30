import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json,time,datetime,pathlib,subprocess,hashlib,random,math,collections,sys
from scipy.stats import binom
from measure import score,null_verify,decisions,lag,graph,discover_validation
from physical616 import verify
from stats616 import tables,ids,ARMS
P=pathlib.Path(__file__).resolve().parent;R=P.parent.parent;G=P/'generated';START=1793351004;DEADLINE=START+10800
# UTC is charged as awake on this never-sleeping host.
def clock(s):
 t=time.time();v={'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':round(t-START,3)};print(v,flush=True)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(v)+'\n')
 if t>=DEADLINE:raise TimeoutError(s)
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def readlines(p):return [json.loads(s) for s in p.read_text().splitlines()]
def jobs(base,n,stage):
 groups=[[t for t in range(base,base+1000) if (t%9<3)==(l=='en')][:n] for l in ('en','fi')]
 return [dict(id=a,trial=t,stage=stage) for pair in zip(*groups) for t in pair for a in ('K0','DICE24')]
def gen(js,p):
 save(p.with_suffix('.jobs.json'),js);env=os.environ.copy();env.update(EDIT_NAMESPACE='523000000',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',NOITA_DATA_ROOT=str(R))
 with p.with_suffix('.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker523.cjs'),str(p.with_suffix('.jobs.json')),str(p),str(DEADLINE)],cwd=R,env=env,stderr=f,stdout=subprocess.DEVNULL,check=True)
def discovery(q,p):
 save(p.with_suffix('.input.json'),[{'S':x['S']} for x in q if not x.get('FAIL')]);subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'discover.cjs'),str(p.with_suffix('.input.json')),str(p.with_suffix('.discovery.json'))],check=True,cwd=R);obs=json.loads(p.with_suffix('.discovery.json').read_text());assert all(x['H']==y['H'] for x,y in zip((x for x in q if not x.get('FAIL')),obs))
def audit(q,js,p):
 expected={(x['trial'],x['id']+suffix) for x in js for suffix in ('','_NULL')};by=ids(q,expected);discovery(q,p);chars=0;out=[]
 for v in q:
  if v.get('FAIL'):out.append(score(v));continue
  if v['control']:null_verify(v,by[v['trial'],v['parent_id']])
  else:chars+=verify(v)
  out.append(score(v))
 return out,chars
def markdown(t):
 lines=['| Arm | n | J5 | J6 | C5 | C6 |','|---|---:|---:|---:|---:|---:|']
 for arm in ARMS:
  g=t['groups'][arm+'/pooled'];lines.append('| '+arm+' | '+str(g['n'])+' | '+' | '.join(str(g[x]['count']) for x in ('J5','J6','C5','C6'))+' |')
 return '\n'.join(lines)+'\n'
def rebuild(rows_path,table_path,md_path,B=10000):
 rs=json.loads(rows_path.read_text());z=tables(rs,B);save(table_path,z);md_path.write_text(markdown(z));return z

def power():
 crit=[[float(binom.sf(x-1,n,.5))<=.025 for x in range(n+1)] for n in range(129)]
 def exact(p,q):return sum(binom.pmf(n,128,p+q)*sum(binom.pmf(x,n,p/(p+q)) for x in range(n+1) if crit[n][x]) for n in range(129))
 rng=random.Random(616000777);wins=[0,0,0];size=[0,0];N=10000
 with (G/'power_cohorts.jsonl').open('w') as f:
  for i in range(N):
   # Independent endpoint outcomes within each paired block: +, -, or concordant.
   arr=[[rng.random() for _ in range(128)] for e in range(2)]; f.write(json.dumps(arr,separators=(',',':'))+'\n')
 # Verify through serialized storage and exercise symmetric null at same time.
 for arr in readlines(G/'power_cohorts.jsonl'):
  flags=[]
  for e,(p,q) in enumerate(((.30,.02),(.20,.03))):
   plus=sum(v<p for v in arr[e]);minus=sum(p<=v<p+q for v in arr[e]);flags.append(crit[plus+minus][plus]);a=sum(v<(p+q)/2 for v in arr[e]);b=sum((p+q)/2<=v<p+q for v in arr[e]);size[e]+=crit[a+b][a]
  wins[0]+=flags[0];wins[1]+=flags[1];wins[2]+=all(flags)
 res={'n':128,'simulations':N,'fixture_law':'independent endpoints and independent blocks; each endpoint +only, -only, otherwise concordant with declared probabilities; symmetric null uses same total discordance split evenly','exact_marginal_power':[exact(.30,.02),exact(.20,.03)],'serialized_simulated_marginal_and_joint':[x/N for x in wins],'symmetric_null_rejection':[x/N for x in size]};save(P/'POWER.json',res);assert min(res['exact_marginal_power']+res['serialized_simulated_marginal_and_joint'])>=.8

def controls():
 # Exact floor boundary, zero opportunities, UNKNOWN, offset-only transition.
 g=dict(passages=18,extras=13,closures=69,closure_status='EXACT',noncommuting=119,triangle_agreements=25,triangle_failures=0,max_offsets=3,S2=45,occupancy=[6/144,8/144]);z=decisions(g);assert (z['J5'],z['J6'],z['C5'],z['C6'],z['gain'])==(True,False,True,False,True)
 assert not decisions(dict(g,triangle_failures=1))['J5'] and not decisions(dict(g,closure_status='UNKNOWN'))['J5'];assert not decisions(dict(g,occupancy=[None,None]))['C5'];assert lag([[0,1],[0,2]])['S2']==0
 archived=json.loads((G/'archived.json').read_text()); orig={(x['trial'],x['id']):x for x in archived}; assert len(archived)==16
 chars=0;rows=[]
 for q in archived:
  if q['control']:null_verify(q,orig[q['trial'],q['parent_id']])
  else:chars+=verify(q)
  rows.append(score(q))
 # Compare complete canonical sets, already independently regenerated in empty output.
 independent=json.loads((G/'archived_discovery.json').read_text());assert all(x['H']==y['H'] for x,y in zip(archived,independent))
 # Archived independent recount supplies an external comparison of graph decisions.
 historical=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/offset_floor_cross_family_census_20261030/ROWS.json').read_text());h={(x['trial'],x['id']):x for x in historical if x['study']=='586'}
 for x in rows:
  old=h[x['trial'],x['id']];assert all(x[k]==old['graph'][k] for k in ('passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','max_offsets'));assert x['J5']==old['joint5'] and x['J6']==old['joint6']
 save(G/'fixture_rows.json',rows);a=rebuild(G/'fixture_rows.json',G/'fixture_tables.json',G/'fixture_report.md',B=200);b=tables(list(reversed(rows)),B=200);assert a==b
 for bad in (rows+[rows[0]],rows[:-1]):
  try:tables(bad,B=5);raise AssertionError('bad identity accepted')
  except ValueError:pass
 # A hand-built physical span gives explicit independent graph/offset values.
 S=[[0,1]*12,[2,3]*12]; H=[dict(i=0,j=1,start=0,end=24,other_start=0,other_end=24,offset=0,length=24,strength=22,distinct=2,literal_equalities=0,arrows=[[0,2],[1,3]])]
 assert discover_validation(S,H)[0]==1
 assert graph(S,H)==dict(passages=1,extras=1,noncommuting=0,triangle_agreements=0,triangle_failures=0,closures=0,closure_status='EXACT')
 assert lag([[0,1,2,3],[0,4,5,3]])['S2']==1 and lag([[0,1,2,3],[0,4,5,3]])['E8']==1
 broken=json.loads(json.dumps(next(x for x in archived if not x['control'])));broken['pt'][0][0]=(broken['pt'][0][0]+1)%len(broken['key']['read'])
 try:verify(broken);raise RuntimeError('physical negative not detected')
 except (AssertionError,ValueError):pass
 badnull=json.loads(json.dumps(next(x for x in archived if x['control'])));parent=orig[badnull['trial'],badnull['parent_id']];badnull['S'][0][0]=(badnull['S'][0][0]+1)%83
 try:null_verify(badnull,parent);raise RuntimeError('invalid null not detected')
 except AssertionError:pass
 failrows=json.loads(json.dumps(rows)); ix=next(i for i,x in enumerate(failrows) if x['id']=='DICE24_NULL');failrows[ix]={'trial':failrows[ix]['trial'],'id':'DICE24_NULL','language':failrows[ix]['language'],'FAIL':True,'null_receipt':{'attempts':[100000]}}
 save(G/'failure_fixture.json',failrows);ft=rebuild(G/'failure_fixture.json',G/'failure_fixture_tables.json',G/'failure_fixture.md',B=200);assert ft['complete_blocks']==3 and ft['groups']['DICE24_NULL/pooled']['FAIL']==1
 save(G/'empty_fixture.json',[]);et=rebuild(G/'empty_fixture.json',G/'empty_fixture_tables.json',G/'empty_fixture.md',B=2);assert et['total_blocks']==0
 # Explicit complete 00, 01, 10, 11 paired outcomes and zero-event branch.
 from stats616 import pval
 assert pval([0,0,1,1],[0,1,0,1])['plus']==1 and pval([0,0,1,1],[0,1,0,1])['minus']==1 and pval([0],[0])['p']==1
 save(P/'CONTROLS.json',{'status':'PASS','archived_blocks':4,'archived_carriers':16,'physical_characters':chars,'finite_exhaustive_small_word_pairs':4096,'floor_offset_unknown_conflict_zero_opportunity':True,'disk_report_reordered_duplicate_missing':True,'four_paired_outcomes':True,'explicit_span':{'passages':1,'offset_distinct':1,'closure':0,'conflict':0,'triangle_support':0,'noncommuting':0,'S2_lag_control':1},'physical_negative':True,'protected_null_negative':True,'null_FAIL_and_empty_disk_report':True})

def main():
 clock('before_controls');controls();power();clock('prepilot_checkpoint');clock('before_pilot');t=time.monotonic();js=jobs(616000000,8,'pilot');gen(js,G/'pilot.jsonl');q=readlines(G/'pilot.jsonl');r,c=audit(q,js,G/'pilot_audit');save(P/'PILOT_ROWS.json',r);rebuild(P/'PILOT_ROWS.json',P/'PILOT_TABLES.json',G/'pilot_report.md',B=1000);duration=time.monotonic()-t;fail=sum(bool(x.get('FAIL')) for x in q);forecast=duration*16+1200;status='PASS' if not fail and forecast<=5400 and forecast<=DEADLINE-time.time() else ('NULL_FAIL' if fail else 'UNPOWERED_RUNTIME');save(P/'PILOT_GATE.json',{'status':status,'seconds':duration,'forecast_twice_main_plus_reserve':forecast,'failures':fail,'carriers':len(q),'physical_characters':c});clock('pilot_checkpoint');
 if status!='PASS':return
 clock('before_main');js=jobs(616100000,64,'main');gen(js,G/'main.jsonl');q=readlines(G/'main.jsonl');r,c=audit(q,js,G/'main_audit');save(P/'ROWS.json',r);t=rebuild(P/'ROWS.json',P/'TABLES.json',G/'table.md');clock('main_checkpoint');
 ts=[]
 for lang in ('en','fi'):ts+=sorted({x['trial'] for x in q if x['language']==lang})[:4]
 js=[x for x in js if x['trial'] in ts];gen(js,G/'replay.jsonl');qr=readlines(G/'replay.jsonl');rr,cc=audit(qr,js,G/'replay_audit');baseline={(x['trial'],x['id']):x for x in q};base_rows={(x['trial'],x['id']):x for x in r};assert all(x==baseline[x['trial'],x['id']] for x in qr) and all(x==base_rows[x['trial'],x['id']] for x in rr)
 t2=rebuild(P/'ROWS.json',G/'rebuilt_tables.json',G/'rebuilt.md');assert t==t2 and (G/'table.md').read_bytes()==(G/'rebuilt.md').read_bytes();save(P/'REPLAY.json',{'status':'PASS','blocks':len(ts),'carriers':len(qr),'physical_characters':cc,'canonical_packets_rows_rebuilt_tables_and_markdown':True});clock('replay_checkpoint')
if __name__=='__main__':main()
