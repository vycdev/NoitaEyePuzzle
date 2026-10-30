"""Serial all-before-family control gate. Census uncertainty bars pilot/main."""
from bridge612 import *
from newcontrols612 import finite,analytic,exact_physical,mid_depth,reachable
from controls612 import encoder_controls,finalizer_controls

def independent_binding(bs,c):
    clock('controls_independent_binding_start');n=max(16,math.ceil(1/c['T1']['empirical_expected_paths_interval'][0]));rows=[]
    for u in range(n):
        b=bs[u%len(bs)];seed=612080000+u;op,_=b.opening(seed);k=family(make_core(seed,b.A),'K0');other=family(make_core(seed+10000,b.A),'K0')
        for rep in (0,1):rows.append(fast_smc(k,b,op,'S1','T1',4096,seed+100000+rep,independent_key=other))
    mean=float(np.mean([r['estimate'] for r in rows]));q=(1/83)**17*(82/83)**7;diff=abs(math.log10(mean/q)) if mean else math.inf
    out=dict(units=n,systems=len(rows),mean=mean,iid_benchmark=q,difference_decades=diff,extinct=sum(r['extinct'] for r in rows),pass_control=diff<=.5)
    save(G/'independent_binding_rows.json',rows);save(P/'CONTROL_INDEPENDENT_BINDING.json',out);clock('controls_independent_binding_complete',**out);return out

def run():
    clock('controls_start');bs=audit();c=json.loads((P/'CENSUS_RESULT.json').read_text());done={}
    stages=[('FINITE',finite),('ANALYTIC',analytic),('PHYSICAL',lambda:exact_physical(bs)),('MID',lambda:mid_depth(bs)),('REACHABLE',lambda:reachable(bs)),('ENCODERS',lambda:encoder_controls(bs)),('FINALIZER',finalizer_controls)]
    if c['classification']=='SUPPORT_ADEQUATE':stages.append(('INDEPENDENT_BINDING',lambda:independent_binding(bs,c)))
    for name,fn in stages:
        clock('before_control_stage',name=name)
        z=fn();done[name]=z
        if not z['pass_control']:
            save(P/'CONTROL_GATE.json',dict(verdict='FAILED_CONTROL',failed=name,completed=list(done),pass_control=False));clock('controls_stopped',failed=name);return
    save(P/'CONTROL_GATE.json',dict(verdict='PASS',completed=list(done),pass_control=True,census_permits_pilot=c['classification']!='UNPOWERED_CENSUS'))
    clock('controls_complete',census_permits_pilot=c['classification']!='UNPOWERED_CENSUS')
if __name__=='__main__':run()
