"""Full, local audit of W595. No LP or MILP solver decisions are trusted."""
from common import *
import numpy as np
from itertools import combinations

def strip_times(d):
    if isinstance(d,dict):
        return {k:strip_times(v) for k,v in d.items() if not k.endswith('seconds')}
    if isinstance(d,list):return [strip_times(x) for x in d]
    return d

def run(name,*args,compare=()):
    t=time.monotonic()
    command=[sys.executable,'-B',Path(__file__).with_name(name+'.py'),*args]
    subprocess.run(command,stdout=subprocess.DEVNULL,check=True)
    for k in compare:
        actual=read_json(BULK/'audit'/(k+'.json'))
        expected=read_json(OUT/(k+'.json'))
        assert strip_times(actual)==strip_times(expected),k
    durations[' '.join([name,*args])]=time.monotonic()-t
    print(name,*args,round(time.monotonic()-t,3),flush=True)

def replay_menu():
    t=time.monotonic()
    b=csv_bodies()
    raw=subprocess.check_output([BULK/'replay_shared',BULK/'arm1'],
        input=''.join(' '.join(map(str,[len(w),*w]))+'\n' for w in b).encode())
    d=read_json(OUT/'shared_replay.json')
    assert raw==(BULK/'shared.bin').read_bytes() and hashlib.sha256(raw).hexdigest()==d['sha']
    durations['replay_shared']=time.monotonic()-t
    print('replay_shared',round(time.monotonic()-t,3),flush=True)

def check_cases():
    from counts import test
    assert test()==read_json(OUT/'counts.json')['tiny']
    from verify import load
    assert all(len(load(name)['cover'])==k for name,k in [
        ('arm1',27),('free17',17),('bound_zero',41),('residual_cells15',27),
        ('residual_groups3',27),('target_pools4',27)])
    assert load('arm0')['status']=='UNSAT'
    assert load('strict_count')['total']==48
    assert load('audit')['counts'][2]>28*load('audit')['counts'][1]

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions must be enabled')
    os.environ['W595_CHECK']='1'
    t=time.monotonic()
    durations={}
    if 'additional' in sys.argv:
        run('adversarial',compare=['adversarial'])
        run('obstructions',compare=['obstructions'])
        run('counterorders',compare=['counterorders'])
        run('isolate',compare=['isolate'])
        receipt=dict(elapsed=time.monotonic()-t,seconds=durations)
        (BULK/'additional.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print('Additional checks passed',receipt['elapsed'])
        sys.exit(0)
    run('words',compare=['words'])
    run('solve','plants',compare=['plants'])
    run('solve','eye',compare=['arm0','arm1'])
    run('ranks',compare=['ranks'])
    run('frontier',compare=['frontier'])
    run('joins',compare=['joins'])
    run('verify',compare=['audit'])
    run('verify','subset',compare=['subset_audit'])
    run('independent',compare=['independent'])
    run('verify_trade',compare=['trade_audit'])
    run('strict_list',compare=['strict_list'])
    run('shared','tiny','menu',compare=['shared_tiny'])
    replay_menu()
    run('verify_shared',compare=['shared_audit'])
    run('verify_shared','size',compare=['profile_audit'])
    run('stocks',compare=['sparse_stocks'])
    run('verify_groups',compare=['bipart_audit'])
    check_cases()
    receipt=dict(elapsed=time.monotonic()-t,seconds=durations)
    (BULK/'rechecked.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('All checks passed',receipt['elapsed'])
