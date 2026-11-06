"""Full-size supplied-key physical CP controls, separate from blind pilots."""
from pd1143_drive_models import *
def run():
    from ortools.sat.python import cp_model as cp
    clock('stage3_fullkey_controls_before');rows=[]
    for d in DESIGNS:
        seed=1143291000+d['index'];rr=random.Random(seed);key=key_draw(d,seed);pt=[[rr.randrange(27) for _ in range(n)] for n in L];ct=encode(d,key,pt);assert literal(d,key,pt)==ct
        m,ks,aa,gg,pos=cp_model(d,ct)
        for k,value in zip(ks,key):m.Add(k==value)
        s=cp.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=9;tick=time.monotonic();status=s.Solve(m);seconds=time.monotonic()-tick
        assert status in [cp.OPTIMAL,cp.FEASIBLE],(d['id'],s.StatusName(status))
        returned=[[s.Value(a) for a in row] for row in aa];assert returned==pt and literal(d,key,returned)==ct
        p=G/f'outputs/fullkey_control_{d["id"]}.json';write(p,dict(design=d,key=key,seed=seed,plaintext=pt,ciphertext=ct,returned=returned))
        rows.append(dict(design=d['id'],seed=seed,seconds=seconds,status='PASS',characters=1027,exact_source=True,literal_reencrypts=True,artifact=pin(p)))
        print('FULLKEY',d['id'],'PASS',round(seconds,4),flush=True)
    write(R/'FULLKEY_CONTROLS1143.json',dict(status='PASS',rows=rows,characters=12*1027,known_key_only=True,no_power_or_gate_credit=True))
    clock('stage3_fullkey_controls_complete')
if __name__=='__main__':run()
