"""Serial subprocess launcher; output sealing precedes answer grading."""
from arc_frontend_common import *
from arc_frontend_check import validate_input, final_label
from arc_frontend_source import arm_input
import subprocess

def run_solver(p,tag,cap=60,mode='JOINT'):
    validate_input(p,p['class_digest'])
    ip=G/'inputs'/f'{tag}.json';op=G/'outputs'/f'{tag}.json'
    write(ip,p)
    tic=time.monotonic()
    # The advertised cap includes Python startup and cleanup. Three seconds
    # are reserved inside it; the process deadline is also enforced externally.
    engine_cap=max(.1,cap-3)
    proc=subprocess.Popen([sys.executable,str(ROOT/'scripts/arc_frontend_engine.py'),str(ip),str(op),'--cap',str(engine_cap),'--mode',mode],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    try:
        out,err=proc.communicate(timeout=cap)
        if proc.returncode:raise RuntimeError((tag,proc.returncode,err[-5000:]))
        z=read(op)
    except subprocess.TimeoutExpired:
        proc.terminate();proc.communicate(timeout=5)
        from arc_frontend_engine import shrink
        z=dict(status='UNKNOWN',external_cap=True,seconds=time.monotonic()-tic,nodes=0,mode=mode,key=None,plaintext=[],**shrink(p))
        write(op,z)
    wall=time.monotonic()-tic;charge(tag,wall)
    z.update(launch_seconds=wall,end_to_end_cap=cap,engine_cap=engine_cap,input_pin=pin(ip),output_pin=pin(op))
    return z

def prepilot():
    clock('stage1_prepilot_before')
    rows=[]
    for i in range(2):
        p=read(G/'inputs'/f'throwaway{i}.json')
        t=read(G/'answers'/f'throwaway{i}.json')
        alt=read(G/'answers'/f'throwaway{1-i}.json')
        for mode in ('PURE4','JOINT'):
            for kind,arm,pt in [('wrong','O6+E',alt['source']['pt']),('true','H+E',t['source']['pt'])]:
                clock('prepilot_case_before',case=i,mode=mode,kind=kind)
                z=run_solver(arm_input(p,pt,arm),f'pre_{i}_{mode}_{kind}',30,mode)
                rows.append(dict(case=i,kind=kind,arm=arm,**{k:v for k,v in z.items() if k not in ('key','plaintext','statistics')}))
                write(D/'PREPILOT_CHECKPOINT.json',dict(rows=rows))
                clock('prepilot_case_complete',status=z['status'],seconds=z['seconds'])
    write(D/'PREPILOT_SEAL.json',dict(outputs=[r['output_pin'] for r in rows],before_selection=True))
    assert not any(r['kind']=='true' and r['status']=='UNSAT' for r in rows)
    def rank(mode):
        rr=[r for r in rows if r['mode']==mode]
        return (sum(r['kind']=='wrong' and r['status']=='UNSAT' for r in rr),sum(r['kind']=='true' and r['status']=='SAT' for r in rr),sum(r.get('shrink_bits') or 0 for r in rr),int(mode=='JOINT'))
    selected=max(('PURE4','JOINT'),key=rank)
    rr=[r for r in rows if r['mode']==selected]
    power=any(r['kind']=='wrong' and (r['status']=='UNSAT' or (r['shrink_bits'] or 0)>=10) for r in rr)
    write(D/'PREPILOT.json',dict(rows=rows,selected=selected,power_passed=power,rank={m:rank(m) for m in ('PURE4','JOINT')}))
    clock('stage1_prepilot_complete',selected=selected,power=power)
    return selected,power
if __name__=='__main__':
    if sys.argv[1]=='prepilot':prepilot()
