"""Frozen two-worker DECK83 development pilot and conditional ladder."""
from d83_1366_common import *
CAP=1440
def wave(specs,label):
    assert len(specs)<=2;clock('before_'+label,True);jobs=[]
    assert clock('reserve_'+label)+CAP<12900,'CLOSE_RESERVE'
    try:
        for case,tag,seed,answer in specs:
            fd=(G/'tmp'/(tag+'.log')).open('w');beg=time.monotonic()
            child=subprocess.Popen([PY,'-B',ROOT/'scripts/d83_1366_child.py',G/f'inputs/{case}.json',G/f'outputs/{tag}.json',str(CAP),str(seed)],stdout=fd,stderr=subprocess.STDOUT)
            event('WORKERS',dict(event='launch',tag=tag,pid=child.pid,cap=CAP+5))
            jobs.append((child,fd,beg,case,tag,answer))
        for child,fd,beg,*_ in jobs:child.wait(timeout=max(1,CAP+5-(time.monotonic()-beg)))
    finally:
        for child,fd,beg,case,tag,answer in jobs:
            if child.poll() is None:
                child.terminate()
                try:child.wait(timeout=5)
                except subprocess.TimeoutExpired:child.kill();child.wait()
            fd.close();event('WORKERS',dict(event='reap',tag=tag,pid=child.pid,returncode=child.returncode,seconds=time.monotonic()-beg))
    for child,fd,beg,case,tag,answer in jobs:assert child.returncode==0,(tag,(G/'tmp'/(tag+'.log')).read_text()[-2500:])
    dump('SEAL_'+label,dict(utc=utc(),outputs=[pin(G/f'outputs/{s[1]}.json') for s in specs]))
    for case,tag,seed,answer in specs:
        args=[PY,'-B',ROOT/'scripts/d83_1366_audit.py',tag,case]
        if answer:args.append(answer)
        call(args,tag+'_certifier',60)
    return [read(R/f'ENDPOINT_{s[1]}.json') for s in specs]
def freeze():
    background();assert read(R/'STAGE0.json')['status']=='PASS'
    s0=read(R/'STAGE0.json')
    dump('FREEZE',dict(utc=utc(),budget_per_restart=CAP,budget_reason='Six matched calls (four plants plus two null) in three two-worker waves require <=1500s/call under75min pilot cap;1440 leaves180s for certificates and checkpoints. Rate-scaled1200s would be2378s and cannot fit the mandated controls. Finite negative is search failure only.',native=pin(G/'search'),lm=[pin(G/f'lm_{la}.bin') for la in ('en','fi')],accept_rule=read(ROOT/'results/portfolio_1360_20261117/FREEZE.json')['rule'],threshold=-2.46,model='L1249 n83 a27, supplied readers3j, names/moves unknown, reset each message',known=766,total=1027,workers=2,threads_each=1,sweep_ratio=s0['sweep_rate_ratio83_to29'],seeds={'en75':[1366201,1366202,1366203,1366204],'fi75':[1366301,1366302],'null75':[1366401,1366402],'fi50':[1366501,1366502]},go='Any75% plant endpoint accepted and >=1007/1027 correct. No certificates means no physical readable recovery; invalid projections reported only as diagnostics.',diagnosis='On noGO, run solver own name-only search with true moves on both languages under timed calls; Stage2 ladder skipped.',stage2='Only onGO:FI50 two calls ifFI75pass; EN75 two extra calls ifEN75fail; null already two matched calls. Fresh handoff only if both languages accepted>=98% at same rung and null clean; create sealed unused alias-checked2EN2FI+null, launch nothing.',code=[pin(ROOT/'scripts'/n) for n in ('d83_1366_child.py','d83_1366_common.py','d83_1366_audit.py','d83_1366_run.py')]))
    checkpoint('pilot_frozen')
def pilot():
    background();clock('stage1_before',True);started=time.monotonic();rows=[]
    for i in (1,2):
        rows+=wave([('fi75',f'fi75_r{i}',1366300+i,'fi'),('en75',f'en75_r{i}',1366200+i,'en')],f'pilot{i}')
        checkpoint('pilot_wave'+str(i))
    rows+=wave([('null75','null75_r1',1366401,None),('null75','null75_r2',1366402,None)],'null')
    go=any(r.get('passes') for r in rows)
    elapsed=time.monotonic()-started;assert elapsed<4500,'STAGE1_75_MIN_LIMIT'
    dump('STAGE1',dict(status='GO' if go else 'STOP_NO_GO',rows=rows,seconds=elapsed,awake_seconds=clock('stage1_complete'),null_clean=all(not r['accepted'] for r in rows if r['case']=='null75'),diagnosis_required=not go,stage2='ADMITTED' if go else 'SKIPPED_RULE'))
    checkpoint('stage1')
if __name__=='__main__':globals()[sys.argv[1]]()
