import sys;sys.dont_write_bytecode=True
"""Owned-worker interruption control; never repeats an interrupted search row."""
from lg1013_batch import *
def main():
 clock('kill_resume_control_begin');before=resource.getrusage(resource.RUSAGE_CHILDREN);b=Batch(27)
 p=packet995(G/'inputs/control_whole_a1_p0.in');hs,s=b.solve('control_kill_warm',p,1);assert hs
 interrupted=read(G/'inputs/ladder_A27_r0_p1_null.json');interrupted['variant']=1;ip=G/'inputs/control_kill_interrupted.in';ip.write_text(encode995(interrupted));b.p.stdin.write(ip.read_text());b.p.stdin.flush();time.sleep(.1);assert b.p.poll()is None;b.p.terminate();b.p.wait(timeout=10);returncode=b.p.returncode;b.closed=True
 for f in [b.p.stdin,b.p.stdout,b.p.stderr]:f.close()
 after=resource.getrusage(resource.RUSAGE_CHILDREN)
 with(G/'BATCH_PROCESSES1013.jsonl').open('a')as f:f.write(canon(dict(A=27,N=83,wall_seconds=time.monotonic()-b.start,cpu_seconds=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,status='OWNED_CONTROL_TERMINATED'))+'\n')
 with Batch(27)as resumed:
  p=packet995(G/'inputs/control_whole_a1_p2.in');got,s2=resumed.solve('control_kill_resume_next',p,1);ans=read(G/'answers/control2.json');assert any(verify(w,p)==ans['text']for w in got)
 seal('KILL_RESUME_OUTPUT_SEAL1013.json',[s,s2]);write(R/'KILL_RESUME1013.json',dict(status='PASS',owned_returncode=returncode,interrupted_input_sha256=sha(ip),interrupted_status='UNKNOWN_INTERRUPTED',interrupted_retried=False,resume='new process begins next untouched row',interrupted_control_calls=1,no_recovery_or_absence_credit=True,remaining_helpers=0))
 clock('kill_resume_control_complete')
if __name__=='__main__':main()
