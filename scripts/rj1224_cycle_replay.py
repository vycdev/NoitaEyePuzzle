"""Closeout reduced replay explicitly covering self-segments and closures.

The original twelve literal controls primarily cover single-window transport.
These twelve extra finite fixtures exercise the interactions between windows.
No frozen solver, cohort, budget, selection or pilot grade is changed.
"""
from rj1224_controls import literal,signature,cspec
from rj1224_solver import *
from rj1224_writes import install
install(globals())
import rj1224_solver as adapter
def verification_run(cmd,label,cap):
    # Closeout verification uses the hard deadline, rather than the numerical
    # campaign's twenty-minute research cutoff. One serial child, same disk gates.
    clock('closeout:'+label);disk('closeout:'+label);start=time.monotonic();log=G/f'outputs/{label}.log';reason='EXIT'
    with log.open('w') as f:
        p=subprocess.Popen(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,env=os.environ.copy());event('CHILDREN1224',dict(action='launch',pid=p.pid,label=label))
        try:
            while p.poll() is None:
                time.sleep(.1)
                if shutil.disk_usage(ROOT).free<3*1024**3:reason='BELOW_3_GiB';p.terminate();break
                if time.monotonic()-start>cap or dt.datetime.now(dt.timezone.utc)>=DEADLINE-dt.timedelta(seconds=60):reason='TIME_LIMIT';p.terminate();break
            try:code=p.wait(timeout=2)
            except subprocess.TimeoutExpired:p.kill();code=p.wait();reason+=':OWN_KILL'
        finally:
            if p.poll() is None:p.kill();p.wait()
    result=dict(code=code,seconds=time.monotonic()-start,reason=reason,log=pin(log));event('CHILDREN1224',dict(action='reaped',pid=p.pid,label=label,**result));return result
def main():
    clock('closeout_cycle_controls');adapter.run=verification_run;rows=[]
    for j in range(12):
        n=5;a=2;lengths=[6,6,6] if j%3==2 else [6,6]
        if j%3==0:cs=[cspec(0,0,1,0,3),cspec(0,1,1,0,3)]
        elif j%3==1:cs=[cspec(0,0,1,1,4),cspec(0,1,1,2,3)]
        else:cs=[cspec(0,0,1,0,4),cspec(1,0,2,0,4),cspec(0,1,2,1,3)]
        rng=random.Random(1224600000+j);pt=[[rng.randrange(a) for _ in range(k)] for k in lengths]
        for group in union_source(cs,lengths):
            b,t=group[0];v=pt[b][t]
            for b,t in group:pt[b][t]=v
        key=uniform_key(1224601000+j,n,a,2);ct=physical(pt,key['T'],key['q'],n,a);expected=literal(ct,cs,n,a);assert expected
        con=constraints(cs,extract(ct,cs),n)
        for engine in ('baseline','joint'):
            o,r=call(f'cycle_replay{j}_{engine}',dict(n=n,a=a,ciphertext=ct,enumerate_all=True),cs,engine,15)
            got={signature(k) for k in o['keys']};assert o['complete'] and got==expected,('CYCLE_REPLAY_MISMATCH',j,engine,len(got),len(expected))
            rows.append(dict(case=j,engine=engine,keys=len(got),self_segments=len(con['segments']),closure_cycles=len(con['cycles']),status='PASS',seconds=r['seconds']))
    assert any(x['self_segments']>0 for x in rows) and any(x['closure_cycles']>0 for x in rows)
    dump('CYCLE_REPLAY1224',dict(utc=utc(),status='PASS',reduced_cases=12,complete_key_set_comparisons=24,rows=rows,scope='Post-pilot correctness replay of same frozen binaries; self-segment, overlapping and triangular-window interactions. No new recovery-gate credit or pilot revision.'))
    print('PASS: 12 interacting-window fixtures, 24 complete key-set comparisons.',flush=True)
if __name__=='__main__':main()
