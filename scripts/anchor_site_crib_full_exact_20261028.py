"""Bounded exact full-latent diagnostics; explicit synthetic inputs, four workers."""
import sys
sys.dont_write_bytecode=True
import json,subprocess,time
from anchor_site_crib_run_20261028 import ROOT,OUT,GEN,ENV,clock,pin

def batch():
    clock('Before full latent-letter exact diagnostics')
    protocol=dict(clock=clock('Freeze exact diagnostic settings'),seconds_per_case=60,mode='full',workers_max=4,cases=[f'fresh_{i}_opening' for i in range(8)],
        selection='First feasible legal full9-body solution; no answers or planted components; no language optimization. Diagnostic companion, not a regrade of the frozen heuristic cohort.',
        source=pin(ROOT/'scripts/anchor_site_crib_exact_20261028.py'))
    with (OUT/'FULL_EXACT_PROTOCOL.json').open('x') as f:json.dump(protocol,f,indent=2)
    rows=[]
    for start in [0,4]:
        assert clock(f'Before full exact batch{start//4}')['remaining_s']>180
        jobs=[]
        try:
            for i in range(start,start+4):
                name=f'fresh_{i}_opening';op=GEN/'outputs'/f'full_exact_{name}.json';assert not op.exists()
                log=(GEN/'logs'/f'full_exact_{name}.log').open('w')
                args=[sys.executable,str(ROOT/'scripts/anchor_site_crib_exact_20261028.py'),str(GEN/'inputs'/f'{name}.json'),str(op),'60','full']
                child=subprocess.Popen(args,cwd=ROOT,env=ENV,stdout=log,stderr=log);jobs.append((name,child,log,op))
            for name,child,log,op in jobs:
                code=child.wait(timeout=100);log.close();assert code==0,(name,code)
                r=json.loads(op.read_text());solutions=r.pop('solutions');rows.append(dict(name=name,found_keys=len(solutions),output=pin(op),**r));print(json.dumps(rows[-1]),flush=True)
        finally:
            for _,child,log,_ in jobs:
                if child.poll() is None:child.terminate();child.wait(timeout=10)
                log.close()
        clock(f'Full exact batch{start//4} checkpoint')
    with (OUT/'FULL_EXACT.json').open('x') as f:json.dump(dict(rows=rows,clock=clock('Full exact checkpoint')),f,indent=2)
if __name__=='__main__':batch()
