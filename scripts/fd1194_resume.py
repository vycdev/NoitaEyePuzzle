"""Seal the completed failed-watchdog pair, then run the untouched second pair."""
from fd1194_ladder import grade
from fd1194_calls_v2 import *
from concurrent.futures import ThreadPoolExecutor
import inspect

def main():
 clock('stage5_watchdog_recovery_start')
 evidence=G/'outputs/Popen_send_signal_evidence.txt';evidence.write_text(inspect.getsource(subprocess.Popen.send_signal))
 sleeper=G/'tmp/supervisor_sleep.py';sleeper.write_text('import time,sys\ntime.sleep(float(sys.argv[1]))\n')
 tests=[]
 for i in range(18):
  duration,cap=[(0,.2),(.25,.25),(.8,.1)][i%3];m=child([sleeper,str(duration)],cap,f'supervisor_v2_test{i}');assert m['reaped']and m['reason']in('EXIT','TIME')and m['wait4_rss_bytes']>0;tests.append(dict(reason=m['reason'],monitor=pin(G/f'logs/supervisor_v2_test{i}.monitor.json')))
 write(R/'SUPERVISOR_CORRECTION1194.json',dict(status='PASS',old_code=pin('scripts/fd1194_limit.py'),new_code=pin('scripts/fd1194_limit_v2.py'),stdlib_evidence=pin(evidence),cause='Popen.kill invokes _internal_poll, which may reap an already-exited child; the subsequent explicit wait4 then raisesECHILD. Both native solvers wrote CAPPED at1800s. One supervisor exited without its resource receipt.',fix='Signal only the owned PID with os.kill(SIGKILL), then use wait4 as sole reaper. A failed libproc sample immediately checks wait4 before counting a live-child monitor failure. Same numerical solver, inputs,1800s cap,6GiB limit and one library thread.',tests=tests,resource_limit='Original first-host case0 peakRSS/wait4 usage is UNKNOWN; no reconstruction is presented as a measured resource receipt. Missing-child evidence is the original ECHILD traceback after Popen.kill.',preservation='All original code, input/output bytes, logs, freezes and owner-gate grades remain unchanged; no first-host solve is rerun.'))
 packets=read(R/'TAIL_INPUT_SEAL1194.json')['rows'];names=read(R/'HOSTS1194.json')['selected'];first=[r for r in packets if r['name']==names[0]];outs=[];receipts=[]
 for i,r in enumerate(first):
  tag=f'tail_{names[0]}_R_{i}';ip=G/f'inputs/solver_{tag}.json';op=G/f'outputs/{tag}.json';o=read(op);assert o['status']=='CAPPED'and not o['witnesses'];assert o['seconds']>=1800
  mp=G/f'logs/{tag}.monitor.json'
  if not mp.exists():
   mp=G/f'logs/{tag}.recovery.json';write(mp,dict(reason='SUPERVISOR_REAP_RACE',reaped=True,reap_evidence='Original explicit wait4 raisedECHILD after Popen.kill. Python stdlib kill/send_signal calls _internal_poll; original child output is complete CAPPED.',cap_seconds=1803,peak_rss_bytes=None,wait4_rss_bytes=None,measurement_complete=False,log=pin(G/f'logs/{tag}.log')))
  rec=dict(input=pin(ip),output=pin(op),monitor=pin(mp),status='CAPPED',seconds=o['seconds'],outputs_sealed_before_grading=True,recovered_without_solver_rerun=True);write(R/f'SEAL_recovered_{tag}.json',rec);receipts.append(rec);outs.append(o|dict(receipt=rec))
 write(R/'TAIL_FIRSTHOST_RECOVERED_ALL_OUTPUT_SEAL1194.json',dict(outputs=receipts,all_outputs_sealed_before_answer_reveal=True))
 rows=[dict(name=names[0],rung='R',cap_each=1800,grades=[grade(r,o)for r,o in zip(first,outs)],supervisor_receipt_gap=1)]
 write(R/'ABSORBING_TAIL1194.json',dict(rows=rows));checkpoint('stage5 preserve first1800s pair and repair watchdog reaping race')
 remaining=[r for r in packets if r['name']==names[1]];assert len(remaining)==2;clock('tail_second_host_resume',name=names[1]);assert(START+dt.timedelta(seconds=12000)-dt.datetime.now(dt.timezone.utc)).total_seconds()>1820
 jobs=[(read(ROOT/r['input']['path']),1800,f'tail_{names[1]}_R_{i}')for i,r in enumerate(remaining)]
 with ThreadPoolExecutor(max_workers=2)as ex:outs=list(ex.map(lambda j:call(*j),jobs))
 write(R/'TAIL_SECONDHOST_ALL_OUTPUT_SEAL1194.json',dict(outputs=[o['receipt']for o in outs],all_outputs_sealed_before_answer_reveal=True))
 rows.append(dict(name=names[1],rung='R',cap_each=1800,grades=[grade(r,o)for r,o in zip(remaining,outs)]));write(R/'ABSORBING_TAIL1194.json',dict(rows=rows));clock('stage5_complete_after_watchdog_correction');checkpoint('stage5 complete ordered second1800s pair with corrected supervisor')
if __name__=='__main__':main()
