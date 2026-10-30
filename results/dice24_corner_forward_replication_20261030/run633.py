import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import json,pathlib,time,datetime,subprocess,hashlib,random,statistics,sys
import audit633 as a
P=pathlib.Path(__file__).resolve().parent;R=P.parent.parent;G=P/'generated';START=datetime.datetime.fromisoformat('2026-10-30T09:42:40+00:00').timestamp();END=START+10800
os.environ.update(EDIT_NAMESPACE='523000000',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(R))
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage):
 now=time.time();x={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_awake_seconds':round(now-START,2),'remaining_seconds':round(END-now,2)}
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 print(x,flush=True)
 if now>=END:raise TimeoutError(stage)
def generate(jobs,name):
 dest=G/(name+'.jsonl');jobfile=G/(name+'.jobs.json');save(jobfile,jobs)
 with (G/(name+'.log')).open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker523.cjs'),str(jobfile),str(dest),str(END-1200)],cwd=R,stdout=log,stderr=log,check=True)
 return [json.loads(s) for s in dest.open()]
def slow(packets,name):
 good=[q for q in packets if not q.get('FAIL')];inp=G/(name+'.input.json');out=G/(name+'.discovery.json');save(inp,[{'S':x['S']} for x in good]);subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'slow_discovery.cjs'),str(inp),str(out)],check=True);assert all(x['H']==y['H'] for x,y in zip(good,json.loads(out.read_text())))
def audit(packets,jobs,slow_trials):
 d={(q['trial'],q['id']):q for q in packets};assert len(d)==len(packets);ts={j['trial'] for j in jobs};assert set(d)=={(t,arm) for t in ts for arm in ('DICE24','DICE24_NULL','K0')}
 row=[];chars=0
 for t in sorted(ts):
  orig=d[t,'DICE24'];k=d[t,'K0'];assert orig['source_hash']==k['source_hash'] and orig['pt']==k['pt'] and orig['book']==k['book'];job=next(j for j in jobs if j['trial']==t);assert orig['book']['id']==job['rotated_book'] and orig['source_trial']==k['source_trial']==job['source_trial'] and orig['key_trial']==k['key_trial']==job['key_trial']
  for arm in ('DICE24','K0'):
   q=d[t,arm];chars+=a.physical(q);assert not any(x==y for s in q['S'] for x,y in zip(s,s[1:]));row.append(a.score(q))
  n=d[t,'DICE24_NULL'];
  if not n.get('FAIL'):a.nullcheck(n,orig)
  row.append(a.score(n))
 slow([q for q in packets if q['trial'] in slow_trials],'slow_'+str(min(ts)))
 return row,chars
def write_report(rows,name):
 t=a.report(rows);save(P/(name+'_TABLES.json'),t);(G/(name+'.md')).write_text(a.markdown(t));return t
def replay(jobs,packets,rows,name):
 fresh=generate(jobs,name);sub={j['trial'] for j in jobs};expected={(x['trial'],x['id']):x for x in packets if x['trial'] in sub};assert all(q==expected[q['trial'],q['id']] for q in fresh);out,chars=audit(fresh,jobs,sub);expectedrows={(r['trial'],r['id']):r for r in rows};assert all(r==expectedrows[r['trial'],r['id']] for r in out);return len(sub),chars

def main():
 clock('before_pilot');pre=json.loads((P/'PREFLIGHT.json').read_text());power=json.loads((P/'POWER.json').read_text());assert pre['status']=='PASS' and power['status']=='PASS';t=time.monotonic();jobs=json.loads((P/'PILOT_JOBS.json').read_text());q=generate(jobs,'pilot');ts=sorted({x['trial'] for x in q});pick=[]
 for lang in ('en','fi'):pick+=sorted({x['trial'] for x in q if x['language']==lang})[:2]
 rows,chars=audit(q,jobs,pick);save(P/'PILOT_ROWS.json',rows);write_report(rows,'PILOT');n,c=replay(jobs,q,rows,'pilot_replay');elapsed=time.monotonic()-t;fails=sum(x.get('FAIL',False) for x in q);forecast=elapsed*32+1200;status='PASS' if not fails and forecast<=5400 and forecast<=END-time.time() else ('INCOMPLETE_NULL' if fails else 'UNPOWERED_RUNTIME');save(P/'PILOT_GATE.json',dict(status=status,seconds=elapsed,forecast_twice_main_plus_reserve=forecast,failures=fails,original_characters=chars,replayed_blocks=n,replay_characters=c,slow_balanced_blocks=4));clock('pilot_checkpoint')
 if status!='PASS':return
 clock('before_main');jobs=json.loads((P/'MAIN_JOBS.json').read_text());q=generate(jobs,'main');rows,chars=audit(q,jobs,[]);save(P/'ROWS.json',rows);table=write_report(rows,'MAIN');clock('main_checkpoint')
 clock('before_validation');pick=[]
 for lang in ('en','fi'):pick+=sorted({x['trial'] for x in q if x['language']==lang})[:4]
 sel=[x for x in jobs if x['trial'] in pick];n,c=replay(sel,q,rows,'main_replay');assert a.report(json.loads((P/'ROWS.json').read_text()))==table;rebuilt=a.markdown(table);assert rebuilt==(G/'MAIN.md').read_text();(G/'rebuilt.md').write_text(rebuilt);save(G/'rebuilt_tables.json',table)
 # Stratified paired block bootstrap, descriptive under fixed source quotas.
 d={(x['trial'],x['id']):x for x in rows};rng=random.Random(633199999);strata=[[t for t in sorted({x['trial'] for x in rows}) if d[t,'DICE24']['language']==lang and not d[t,'DICE24_NULL'].get('FAIL')] for lang in ('en','fi')];diff=lambda t:int(d[t,'DICE24']['C5'])-int(d[t,'DICE24_NULL']['C5']);values=sorted(sum(diff(rng.choice(s)) for s in strata for _ in s)/sum(map(len,strata)) for _ in range(10000)) if sum(map(len,strata)) else [];save(P/'VALIDATION.json',dict(status='PASS',all_originals=2*len({x['trial'] for x in q}),physical_characters=chars,nulls_checked=sum(x['id']=='DICE24_NULL' and not x.get('FAIL') for x in q),replay_blocks=n,replay_characters=c,packets_rows_slow_discovery_and_report_equal=True,bootstrap_c5_difference_95=[values[249],values[9749]] if values else None));clock('validation_checkpoint')
if __name__=='__main__':
 try:main()
 except Exception as e:
  save(P/'STOP.json',{'status':'FAILED_CONTROL','error':repr(e),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});raise
