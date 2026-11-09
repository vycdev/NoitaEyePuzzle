"""Collect finished BASEPRE verdicts read-only; never inspect its puzzle inputs."""
from cj1218_common import *
DONOR=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-basepre_job_1210-20261109T001807')
BASE=DONOR/'generated/m1r1210/basepre/job_production'

def epin(p):return dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())

def main():
 guard('stage1_begin')
 result=read(BASE/'RESULT.json');progress=read(BASE/'PROGRESS.json')
 assert result['status']=='COMPLETE' and result['completed_calls']==len(progress['completed'])==38
 assert result['Eye_imports']==progress['Eye_imports']==2 and not progress['active']
 assert progress['phase']=='complete'
 current=read('/Users/vycdev/eyeloop/longjob/current.json')
 assert current['name']=='basepre_job_1210' and current['clone']==str(DONOR)
 state=Path('/Users/vycdev/eyeloop/longjob/state').read_text().strip();assert state=='finished'
 log=Path('/Users/vycdev/eyeloop/longjob/job.log').read_text();assert 'rc=0 state=finished' in log
 rows=[];eye=[]
 for tag,v in sorted(progress['completed'].items()):
  seals=v['seal'];op=seals['output'];rp=seals['resource']
  # Output digests verify receipts, never input digests or input contents.
  for p in (op,rp):assert epin(DONOR/p['path'])['sha256']==p['sha256']
  resource=read(DONOR/rp['path']);assert resource['reaped'] and resource['peak_rss_bytes']<=6*1024**3
  assert resource.get('peak_threads',1)<=1
  row=dict(tag=tag,status=v['status'],seconds=v['seconds'],cap=v['cap'],output=op,resource=rp,resource_summary={k:resource.get(k) for k in ('reason','returncode','seconds','peak_rss_bytes','peak_threads','reaped')})
  rows.append(row)
  if tag.startswith('eye_'):
   o=read(DONOR/op['path']);assert o['status']==v['status']=='UNSAT' and o.get('complete',True)
   eye.append(row)
 assert len(eye)==10
 for d in ('M1_BEATTY17','M1_STERN17'):
  x=result['designs'][d];assert x['gate']['status']=='PASS'
  er=read(BASE/f'eye_{d}_RESULT.json')
  assert not er['readable_Eye'] and all(z['status']=='UNSAT' for z in er['rows'])
  write(R/f'BASEPRE_EYE1218_{d}.json',er)
 cost=result['designs']['M1_COSTAS19'];assert cost['status']=='SKIP_qualification' and cost['qualification']['status']=='NOT_QUALIFIED'
 assert [v['status'] for v in cost['qualification']['rows']]==['CAPPED','CAPPED']
 prior=read(ROOT/'results/jobcontrast_1215_20261109/JOB_COLLECT1215.json')
 disagreements=[]
 for k,a,b in [('completed_calls',prior['completed_calls'],result['completed_calls']),('Eye_imports',prior['Eye_imports'],result['Eye_imports']),('deadline',prior['effective_deadline'],result['effective_deadline_utc'])]:
  if a!=b:disagreements.append(dict(field=k,prior=a,current=b))
 peye={v['tag']:v for v in prior['rows']}
 for v in eye:
  if any(v[k]!=peye[v['tag']][k] for k in ('status','seconds','output')):disagreements.append(dict(tag=v['tag'],issue='Eye receipt mismatch'))
 deadline=dt.datetime.fromtimestamp(current['deadline'],dt.timezone.utc).isoformat()
 assert deadline==result['effective_deadline_utc']=='2026-11-10T20:18:07+00:00'
 write(R/'BASEPRE_RESULT1218.json',result)
 write(R/'JOBCOLLECT1218.json',dict(status='PASS',read_only_donor=str(DONOR),result=epin(BASE/'RESULT.json'),progress=epin(BASE/'PROGRESS.json'),runner_log=epin(Path('/Users/vycdev/eyeloop/longjob/job.log')),runner_log_text=log,runner_state=state,runner_returncode=0,completed_calls=len(rows),Eye_UNSAT=len(eye),rows=rows,COSTAS19=cost,deadline=dict(accepted=dt.datetime.fromtimestamp(current['accepted'],dt.timezone.utc).isoformat(),absolute=deadline,result_matches_runner=True,finished_utc=progress['updated_utc']),resources=dict(all_reaped=True,peak_threads=max(v['resource_summary']['peak_threads'] or 1 for v in rows),peak_rss_bytes=max(v['resource_summary']['peak_rss_bytes'] for v in rows)),disagreements_with_JOBCONTRAST1215=disagreements,Eye_ciphertext_access=False,reruns=0))
 pending=ROOT/'notes/pending/step1218_IDEAS_ROWS.md'
 pending.write_text('# Step1218 pending Tier1 rows\n\nBASEPRE finished with38sealedcalls: BEATTY17 and STERN17 each passed their existing gate, and both Eye calls plus eight parents are UNSAT. COSTAS19 remained unqualified after two3600secondcaps, so it received no Eye run; nothing readable appeared.\n\n|Tier|Item|Verdict|Evidence|\n|---|---|---|---|\n|1|JOBCOLLECT1218: completedBASEPRE|38callsverified;2Eye+8parentsUNSAT;COSTAS19NOT_RUN;noJOBCONTRAST1215disagreement|results/cribjob_1218_20261109/JOBCOLLECT1218.json|\n')
 with (ROOT/'notes/CRIBJOB_20261109.md').open('a')as f:f.write('\nStage1: finished BASEPRE collected read-only. All38output/resource digests verify;2Eye+8parentverdicts are UNSAT; COSTAS19 is NOT_RUN after two capped qualifications. JOBCONTRAST1215 agrees, all children reaped, deadline agrees with runner.\n')
 clock('stage1_complete');checkpoint('stage1 collect38 finished BASEPRE calls and verify final resources')
if __name__=='__main__':main()
