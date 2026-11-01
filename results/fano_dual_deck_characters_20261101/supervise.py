"""Await every own child; only own newly created handle is signalled."""
import json
import resource
import subprocess
import sys
import time
from runtime import ROOT,entry,write,now

PY='/Users/vycdev/eyeloop/venv/bin/python3.12'
def main(args):
    entry();before=resource.getrusage(resource.RUSAGE_CHILDREN);wall=time.monotonic()
    probe=args==['rehearsal']
    if args and args[0]=='script':
        script=ROOT/args[1]
        if script.parent!=ROOT or script.suffix!='.py':raise ValueError('owned script only')
        tail=[str(script)]+args[2:]
    else:tail=[str(ROOT/'worker.py')]+(['probe'] if probe else args)
    command=[PY,'-I','-S','-B',str(ROOT/'boot754.py')]+tail
    p=None;collected=False;out=b'';err=b'';rc=None
    try:
        p=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=ROOT.parents[1])
        if probe:
            try:out,err=p.communicate(timeout=.15)
            except subprocess.TimeoutExpired:p.terminate();out,err=p.communicate(timeout=5)
        else:out,err=p.communicate(timeout=120)
        collected=True;rc=p.returncode
    finally:
        if p is not None and not collected:
            p.kill();out,err=p.communicate();collected=True;rc=p.returncode
        after=resource.getrusage(resource.RUSAGE_CHILDREN)
        record={'args':args,'utc':now(),'returncode':rc,'collected':collected,
                'child_cpu':after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,
                'elapsed':time.monotonic()-wall,'stdout':out.decode(errors='replace'),'stderr':err.decode(errors='replace')}
        with (ROOT/'CHILDREN.jsonl').open('a') as f:f.write(json.dumps(record)+'\n')
        print(json.dumps(record),flush=True)
    if not ((probe and rc==-15) or (not probe and rc==0)):raise SystemExit(1)

if __name__=='__main__':main(sys.argv[1:])
