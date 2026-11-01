"""One owned worker, always collected, only newly owned probe signalled."""
import json,resource,subprocess,sys,time
from runtime import ROOT,entry,now
PY='/Users/vycdev/eyeloop/venv/bin/python3.12'
def main(args):
    entry();before=resource.getrusage(resource.RUSAGE_CHILDREN);start=time.monotonic()
    probe=args==['rehearsal'];tail=[str(ROOT/'worker.py'),'probe'] if probe else [str(ROOT/args[0])]+args[1:]
    assert probe or (ROOT/args[0]).parent==ROOT
    command=[PY,'-I','-S','-B',str(ROOT/'boot754.py')]+tail
    child=None;collected=False;out=b'';err=b'';rc=None
    try:
        child=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=ROOT.parents[1])
        if probe:
            try:out,err=child.communicate(timeout=.2)
            except subprocess.TimeoutExpired:child.terminate();out,err=child.communicate(timeout=5)
        else:out,err=child.communicate(timeout=90)
        collected=True;rc=child.returncode
    finally:
        if child is not None and not collected:child.kill();out,err=child.communicate();collected=True;rc=child.returncode
        after=resource.getrusage(resource.RUSAGE_CHILDREN)
        record={'utc':now(),'args':args,'returncode':rc,'collected':collected,
           'child_cpu':after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,
           'parent_cpu':time.process_time(),'elapsed':time.monotonic()-start,
           'stdout':out.decode(errors='replace'),'stderr':err.decode(errors='replace')}
        with (ROOT/'CHILDREN.jsonl').open('a') as f:f.write(json.dumps(record)+'\n')
        print(json.dumps(record),flush=True)
    assert (probe and rc==-15) or (not probe and rc==0),'required stage failed: STOP, no retry'
if __name__=='__main__':main(sys.argv[1:])
