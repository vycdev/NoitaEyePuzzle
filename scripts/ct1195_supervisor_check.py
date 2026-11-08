"""Mechanical wait4 race repair and its own-child supervisor checks."""
from ct1195_common import *

def main():
 rows=[]
 for script,args,cap,mem,want in [('scripts/m101_1175_dummy_exact.py',[],20,1024**3,'EXIT'),('scripts/m101_1175_dummy.py',['large'],20,1024**3,'MEMORY'),('scripts/m101_1175_dummy.py',['sleep'],1,1024**3,'TIME')]+[('scripts/m101_1175_dummy_exact.py',[],.1,1024**3,None)]*16:
  r=child(script,args,cap,f'supervisor_check_{len(rows)}',mem);assert r['reaped'] and (want is None or r['reason']==want);assert r['reason'] in ('EXIT','TIME','MEMORY');rows.append(r)
 # The prior missing monitor receipt has no proof credit. Popen.kill's
 # internal poll had already reaped the direct child; the double wait4 is
 # the recorded exception. No process lookup or process intervention.
 tag='pilot_null0_d1_7';ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';lp=G/f'logs/{tag}_0.log';seal=dict(input=pin(ip),output=pin(op) if op.exists() else None,monitor=dict(reason='SUPERVISOR_RACE_UNRESOLVED',seconds=6.5,cap_seconds=5,peak_rss_bytes=0,reaped=True,tag=tag,log=pin(lp),max_consecutive_faults=0,supervisor_returncode=1,qualification='No monitor receipt due double wait4; charge6.5seconds conservatively; no SAT/UNSAT credit.'),utc=dt.datetime.now(dt.timezone.utc).isoformat(),sealed_before_grading=True)
 write(G/f'seals/SEAL_{tag}.json',seal)
 with (R/'SEAL_INDEX1195_000.jsonl').open('a') as f:f.write(json.dumps(dict(tag=tag,input=seal['input'],output=seal['output'],status_monitor=seal['monitor']['reason'],seconds=6.5,seal=pin(G/f'seals/SEAL_{tag}.json')))+'\n')
 write(R/'SUPERVISOR_REPAIR1195.json',dict(before_further_pilot=True,old_supervisor=pin('scripts/m101_1175_limit.py'),old_failure_log=pin(lp),local_supervisor=pin('scripts/ct1195_limit.py'),change='Replace Popen.kill (which may poll/reap an already exited child) by os.kill on the owned child PID, catching ESRCH. wait4 remains the sole reaper. No solver/branch/proof changes.',affected_call=seal,checks=rows,status='PASS',resumption='Reuse all sealed calls byte-exact, charge their monitored time plus0.1seconds percall on resume; failed call remains capped. No decoder setting or source changed.'))
 checkpoint('mechanical own-child supervisor wait4 race fix checks and conservative unresolved receipt')
if __name__=='__main__':main()
