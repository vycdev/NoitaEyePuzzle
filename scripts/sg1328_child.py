"""One timed, reaped numerical child for the SHORTGAP puzzle experiment."""
from sg1328_common import *

def main():
    stage=sys.argv[1];clock('launch_'+stage,launch=True)
    remain=LIMIT-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-180
    cap=min(dict(stage0=1500,dev=1800,stage1=4200,stage2=1200,audit=900)[stage],remain)
    assert cap>0
    with (G/(stage+'.log')).open('w') as log:
        begin=time.monotonic()
        proc=subprocess.Popen([sys.executable,'-B',str(ROOT/'scripts/sg1328_run.py'),stage],
            cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,env=os.environ.copy())
        with (R/'CHILDREN.jsonl').open('a') as f:
            f.write(json.dumps(dict(event='launch',stage=stage,pid=proc.pid,utc=utc(),timeout=cap))+'\n')
        timedout=False
        try:rc=proc.wait(timeout=cap)
        except subprocess.TimeoutExpired:
            timedout=True;proc.terminate()
            try:rc=proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.kill();rc=proc.wait()
        with (R/'CHILDREN.jsonl').open('a') as f:
            f.write(json.dumps(dict(event='reaped',stage=stage,pid=proc.pid,utc=utc(),
                returncode=rc,timed_out=timedout,seconds=time.monotonic()-begin))+'\n')
    print((G/(stage+'.log')).read_text()[-5000:])
    assert rc==0 and not timedout
    clock('reaped_'+stage)

if __name__=='__main__':main()
