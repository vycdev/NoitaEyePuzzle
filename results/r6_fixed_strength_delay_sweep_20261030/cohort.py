"""Frozen cohorts; source/discovery borrowed from 632, measurements own."""
import os
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[n]='1'
import pathlib,sys,json,subprocess,datetime,time,hashlib,collections
import numpy as np
import codec,reducer,report,audit
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';ROOT=D.parents[1];START=datetime.datetime.fromisoformat('2026-10-30T10:21:00+00:00');DEADLINE=START.timestamp()+6000
ENV=os.environ.copy();ENV.update(EDIT_NAMESPACE='654000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);r={'stage':stage,'utc':now.isoformat(),'elapsed_seconds':(now-START).total_seconds(),'remaining_total_seconds':7200-(now-START).total_seconds()};
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
 print(json.dumps(r),flush=True)
 if now.timestamp()>=DEADLINE:raise TimeoutError('delivery reserve reached')
 return r
def balanced(base,n):
 out=[[],[]]
 while min(map(len,out))<n//2:
  i=0 if base%9<3 else 1
  if len(out[i])<n//2:out[i].append(base)
  base+=1
 return [x for pair in zip(*out) for x in pair]
def generate(stage,n,base):
 clock(stage+'_start');g=G/stage;g.mkdir();ts=balanced(base,n);jobs=[{'id':a,'trial':t,'stage':stage} for t in ts for a in report.ARMS];(g/'jobs.json').write_text(json.dumps(jobs));start=time.monotonic()
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker.cjs'),str(g/'jobs.json'),str(g/'packets.jsonl'),str(DEADLINE)],cwd=ROOT,env=ENV,check=True,timeout=max(1,DEADLINE-time.time()))
 return ts,time.monotonic()-start
def score(stage,ts,slowblocks):
 g=G/stage;ps=[json.loads(x) for x in (g/'packets.jsonl').read_text().splitlines()];assert len(ps)==6*len(ts);start=time.monotonic();rows=[];chars=0; slow_seconds=0;slowcount=0
 grouped=collections.defaultdict(list)
 for p in ps:grouped[p['trial']].append(p)
 assert len(grouped)==len(ts)
 for t in ts:
  group=grouped[t];assert [p['id'] for p in group]==report.ARMS
  assert len({p['source_hash'] for p in group})==1 and all(p['pt']==group[0]['pt'] and p['source_audit']==group[0]['source_audit'] for p in group)
  rail=group[1:];assert all(p['key']['deck']==rail[0]['key']['deck'] and p['key']['pair_orders']==rail[0]['key']['pair_orders'] and p['key']['actions']==rail[0]['key']['actions'] for p in rail)
  for p in group:
   chars+=codec.verify(p);r=reducer.score(p);assert audit.raw(p['S'])==(r['lag_counts'],r['opportunities']);assert not r['doubles'];rows.append(r)
   if t in slowblocks:
    t0=time.monotonic();H=audit.slow_detect(p['S']);assert H==p['H'];z=audit.graph(p['S'],H);assert all(r[k]==v for k,v in z.items()),(p['id'],t,[(k,r[k],v) for k,v in z.items() if r[k]!=v]);slow_seconds+=time.monotonic()-t0;slowcount+=1
  if time.time()>=DEADLINE:raise TimeoutError('score deadline')
 elapsed=time.monotonic()-start
 if stage=='pilot':
  sensitivity={a:sum(grouped[t][j]['S']!=grouped[t][3]['S'] for t in ts) for j,a in enumerate(report.ARMS) if a not in ('K0','R_6_3')}
  assert all(v>0 for v in sensitivity.values());(D/'PILOT_INSTRUMENT.json').write_text(json.dumps({'status':'PASS','interpretation':'Deterministic cohort detects output change across delays; no gain or monotonicity gate','changed_from_d3_blocks':sensitivity},indent=2)+'\n')
 with (g/'scores.jsonl').open('w') as f:
  for r in rows:f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
 t0=time.monotonic();s=report.summarize(rows);c=report.contrasts(rows);js,md=report.render_status('OK',rows);(D/(stage.upper()+'_SUMMARY.json')).write_text(json.dumps(s,indent=2,sort_keys=True)+'\n');(D/(stage.upper()+'_CONTRASTS.json')).write_text(json.dumps(c,indent=2,sort_keys=True)+'\n');(D/(stage.upper()+'_TABLE.md')).write_text(md);assert json.loads(js)['summary']==s
 render=time.monotonic()-t0
 receipt={'status':'PASS','blocks':len(ts),'packets':len(ps),'physical_characters':chars,'lag_recounts':len(ps),'slow_blocks':len(slowblocks),'slow_packets':slowcount,'score_seconds':elapsed,'slow_seconds':slow_seconds,'report_seconds':render,'ids':list(slowblocks)};(D/(stage.upper()+'_CHECKPOINT.json')).write_text(json.dumps(receipt,indent=2)+'\n');clock(stage+'_checkpoint');return receipt
if __name__=='__main__':
 stage=sys.argv[1];n=16 if stage=='pilot' else 64;base=654100000 if stage=='pilot' else 654000000
 ts,gen=generate(stage,n,base);slow=set(ts[:2] if stage=='pilot' else ts[:16]);r=score(stage,ts,slow);r['generation_seconds']=gen
 if stage=='pilot':
  # Forecast includes 4x full pilot, main slow audit at 8x pilot sample,
  # 8/16 regenerated packets, report and bootstrap, doubled conservatively.
  core=r['score_seconds']-r['slow_seconds'];forecast=2*(4*gen+4*core+8*r['slow_seconds']+4*r['report_seconds']+gen*.5+60)
  left=DEADLINE-time.time();status='PASS' if forecast<=5400 and forecast<=left else 'UNPOWERED_RUNTIME';out={'status':status,'pilot_generation_seconds':gen,'pilot_scoring_seconds':r['score_seconds'],'pilot_slow_seconds':r['slow_seconds'],'pilot_report_seconds':r['report_seconds'],'doubled_forecast_seconds':forecast,'remaining_research_seconds':left,'scope':'64 all-arm physical and raw audits; 16 all-arm slow blocks; eight complete-block regenerations; reporting and fixed reserve','pilot_excluded':True};(D/'RUNTIME.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
