"""Complete the current frozen width after an orchestration exception.

No scientific fitter or settings change. Retain ERROR as a failed control;
reap receipts account for the original runner's finally block. A peer stopped
by that block receives only its unused cumulative 600-second child budget.
"""
from sp1265_campaign import *
import ctypes

def main():
 clock('stage3_same_width_execution_repair');ensure_freeze();end=(G/'campaign.log').stat().st_mtime;cases=read(R/'INPUTS_width6.json')['cases'];events=list(map(json.loads,(R/'CHILDREN1265.jsonl').read_text().splitlines()));launched={e['tag']:e for e in events if e['event']=='launch'};reaped={e['tag']:e for e in events if e['event']=='reap'}
 dump('EXECUTION_REPAIR1265',dict(utc=utc(),reason='Original runner raised on a control process exception and its finally block killed/waited the other live child. Complete only this existing width; no new cases, scientific changes, refreeze or promotion. Control error is retained and forces width failure.',original_controller_exit=1,original_failure_log=pin(G/'campaign.log'),frozen_code_unchanged=True,budget='Each case has at most600 cumulative own-child seconds, including abandoned startup. No time from a stopped attempt is refunded.'))
 live=[];rows={};pending=[]
 for c in cases:
  tag=c['tag'];ip=ROOT/c['input']['path'];op=G/'outputs'/(tag+'.json');log=op.with_suffix('.log');prior=0.
  if tag in reaped:
   e=reaped[tag];rows[tag]=dict(tag=tag,status=read(op)['status'],keys=len(read(op)['keys']),seconds=e['seconds'],input=pin(ip),output=pin(op),log=pin(log));continue
  if tag in launched:
   e=launched[tag];start=dt.datetime.fromisoformat(e['utc']).timestamp();prior=max(0.,end-start)+.5
   reason='FROZEN_FITTER_INFEASIBLE_SUPPORT'if '_shuffle'in tag else'ORIGINAL_RUNNER_STOPPED_PEER_AFTER_CONTROL_ERROR'
   event('CHILDREN1265',dict(event='reap',tag=tag,pid=e['pid'],returncode=1 if '_shuffle'in tag else None,reason=reason,seconds=prior,verified_by='Original sp1265_jobs.batch finally killed/waited every live child; owning exec session returned exit1.',timing='Conservative controller-log endpoint plus0.5s'))
   if '_shuffle'in tag:
    write(op,dict(status='ERROR',reason=reason,keys=[],seconds=prior,complete=False));rows[tag]=dict(tag=tag,status='ERROR',keys=0,seconds=prior,input=pin(ip),output=pin(op),log=pin(log));continue
   if log.exists():log.rename(log.with_suffix('.interrupted.log'))
  pending.append((c,prior))
 try:
  while pending or live:
   while pending and len(live)<2:
    c,prior=pending.pop(0);tag=c['tag'];clock('same_width_call_'+tag);ip=ROOT/c['input']['path'];op=G/'outputs'/(tag+'.json');assert not op.exists();log=op.with_suffix('.log');fd=log.open('w');tick=time.monotonic();env=os.environ.copy();env['TC1245_CASE_STARTED_MONO']=str(tick-prior);child=subprocess.Popen([PY,'-B','scripts/sp1265_fit.py','solve',str(ip),str(op)],stdout=fd,stderr=subprocess.STDOUT,env=env);event('CHILDREN1265',dict(event='launch',tag=tag,pid=child.pid,cap=600-prior,prior_seconds=prior));live.append(dict(c=c,prior=prior,child=child,fd=fd,tick=tick,op=op,log=log,ip=ip))
   for d in live[:]:
    ch=d['child'];rc=ch.poll();elapsed=time.monotonic()-d['tick'];why=None
    if rc is None and elapsed+d['prior']>=599.5:why='CUMULATIVE_600_SECOND_CAP';ch.kill();rc=ch.wait()
    if rc is None:continue
    ch.wait();d['fd'].close();total=elapsed+d['prior'];op=d['op'];tag=d['c']['tag']
    if rc!=0 or not op.exists():
     if op.exists():op.rename(op.with_suffix('.uncredited.json'))
     write(op,dict(status='CAPPED'if why else'ERROR',reason=why or'FROZEN_FITTER_PROCESS_ERROR',keys=[],seconds=total,complete=False))
    out=read(op);rows[tag]=dict(tag=tag,status=out['status'],keys=len(out['keys']),seconds=total,input=pin(d['ip']),output=pin(op),log=pin(d['log']),prior_aborted_seconds=d['prior']);event('CHILDREN1265',dict(event='reap',tag=tag,pid=ch.pid,returncode=rc,reason=why,seconds=elapsed,cumulative_case_seconds=total));print('DONE',tag,out['status'],round(total,3),flush=True);live.remove(d)
   if live:time.sleep(.5)
 finally:
  for d in live:
   if d['child'].poll()is None:d['child'].kill()
   d['child'].wait();d['fd'].close()
 ordered=[dict(rows[c['tag']],type=c['type'],k=26)for c in cases];dump('CALLS_width6',dict(utc=utc(),rows=ordered));seal=[]
 for r in ordered:
  rr=dict(r);op=ROOT/r['output']['path']
  for suffix,key in [('.marginals.npy','marginals'),('.soft.json','soft'),('.round.json','rounding')]:
   fp=Path(str(op)+suffix)
   if fp.exists():rr[key]=pin(fp)
  seal.append(rr)
 dump('SEAL_width6',dict(utc=utc(),before_answer_reveal=True,procedural_not_OS_blinding=True,rows=seal,all_original_cases_retained=True))
 g=grade('width6',cases,ordered);missing=[x['tag']for x in g['rows']if 'accuracy'not in x];dump('LADDER1265',dict(utc=utc(),rows=[dict(support=6,passed=False,certified=g['certified'],plants=2,plant_moved_top1=g['aggregate']['plant']['moved_top1_accuracy'],shuffle_moved_top1=g['aggregate']['shuffle']['moved_top1_accuracy']if not missing else None,counting=bits(6),missing_accuracy=missing,error_retained=True)],highest_passing=None));dump('WIDTH_FAILURE1265',dict(utc=utc(),reason='A required matched control crashes in discrete support initialization. No complete plant/control pass can be claimed; all original cases retained. Stop remaining widths and cohort.',missing_accuracy=missing,scientific_fitter_unchanged=True));checkpoint('Width6 original frozen cases sealed with control error retained')
if __name__=='__main__':main()
