from common662 import *
import argparse,subprocess
from finalize662 import write

def generate(jobs,dest,mode='main'):
    jobsfile=dest.with_suffix('.jobs.json');save(jobsfile,jobs)
    with dest.with_suffix('.log').open('w') as log:
        subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(P/'worker662.cjs'),str(jobsfile),str(dest),mode,str(DEADLINE-1200)],cwd=ROOT,stdout=log,stderr=log,check=True)
    return [json.loads(s) for s in dest.open()]

def entry(argv=None):
    p=argparse.ArgumentParser();p.add_argument('--fixture');p.add_argument('--flags');p.add_argument('--out');p.add_argument('--inject-control-failure',action='store_true');p.add_argument('--inject-reading-failure',action='store_true');args=p.parse_args(argv)
    if not args.fixture:
        from study662 import run
        return run()
    flags=json.loads(pathlib.Path(args.flags).read_text()) if args.flags else {}
    if args.inject_control_failure:flags['control_pass']=False
    if args.inject_reading_failure:flags['reading_correct']=False
    rows=json.loads(pathlib.Path(args.fixture).read_text());return write(rows,pathlib.Path(args.out),'REPORT',flags)
if __name__=='__main__':entry()
