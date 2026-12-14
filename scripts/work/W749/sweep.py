"""One process per traversal. Operations are appended in the specified order. No retries on a cap."""
import os
import resource
import subprocess
import sys
import time
from common import TMP

MENU = {'R':(0,0,82),'1':(1,0,82),'2':(2,0,82),'3':(3,0,82),
        '4':(4,0,1),'4+':(4,1,82),'5':(5,0,1),'5+':(5,1,82),
        '6':(6,0,1),'6+':(6,1,82),'7':(7,0,1),'8':(8,0,1),'9':(9,0,1)}


def run(method,groups):
    log=TMP/(method+'.cpu')
    used=float(log.read_text()) if log.exists() else 0
    for tag in groups:
        remain=int(1498-used)
        if remain<1:
            raise TimeoutError('No remaining CPU budget')
        def limit():
            resource.setrlimit(resource.RLIMIT_CPU,(remain,remain))
        t=time.perf_counter()
        out=TMP/f'{method}_{tag}.jsonl'
        with (TMP/'packet.txt').open() as f,out.open('x') as g:
            p=subprocess.Popen([TMP/method,*map(str,MENU[tag])],stdin=f,stdout=g,preexec_fn=limit)
            _,status,r=os.wait4(p.pid,0)
            p.returncode=os.waitstatus_to_exitcode(status)
        cpu=r.ru_utime+r.ru_stime
        used+=cpu
        log.write_text(str(used))
        print(method,tag,p.returncode,round(cpu,4),round(used,4),round(time.perf_counter()-t,4),flush=True)
        if p.returncode:
            sys.exit(1)


if __name__=='__main__':
    run(sys.argv[1],sys.argv[2:])
