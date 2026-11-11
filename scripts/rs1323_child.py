"""One timed, reaped task child; no parallel numerical workers."""
from rs1323_common import *

def main():
    stage=sys.argv[1];clock('launch_'+stage,launch=True)
    remain=LIMIT-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-180
    cap=min({'stage0':300,'freeze':120,'stage1':7200,'stage2':300,'audit':1200}[stage],remain)
    assert cap>0
    cmd=[sys.executable,'-B',str(ROOT/'scripts/rs1323_run.py'),stage]
    begin=time.monotonic()
    with (G/(stage+'.log')).open('w') as f:
        proc=subprocess.Popen(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,
                              env=os.environ.copy(),start_new_session=True)
        with (R/'CHILDREN.jsonl').open('a') as out:
            out.write(json.dumps(dict(event='launch',stage=stage,pid=proc.pid,utc=utc(),timeout=cap))+'\n')
        timedout=False
        try:rc=proc.wait(timeout=cap)
        except subprocess.TimeoutExpired:
            timedout=True;proc.terminate()
            try:rc=proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.kill();rc=proc.wait()
        with (R/'CHILDREN.jsonl').open('a') as out:
            out.write(json.dumps(dict(event='reaped',stage=stage,pid=proc.pid,utc=utc(),
                       returncode=rc,timed_out=timedout,seconds=time.monotonic()-begin))+'\n')
    print((G/(stage+'.log')).read_text()[-6000:])
    assert rc==0 and not timedout
    clock('reaped_'+stage)

if __name__=='__main__':main()
