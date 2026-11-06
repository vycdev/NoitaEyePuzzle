"""Power-stage solver choice, frozen before any fresh1143newpilot input.

The COUNT adapter's original fixed-search walls remain unchanged. This exact
CP model uses automatic search for the subsequent fresh power test, without
language scores, cribs or supplied keys. Development controls earn no credit.
"""
from pd1143_drive_models import *
def solve_power(d,ct,n=83,A=27,seconds=9,all_keys=False):
    if d['source']!='P':return solve(d,ct,n,A,seconds=seconds,all_keys=all_keys)
    # Necessary exact opening constraint, independent of later text clocks.
    import pd1143_models as opening
    prefix=[row[:d.get('opening',49)] for row in ct]
    if opening.solve(d,prefix,n,A)['status']=='UNSAT':
        return dict(status='UNSAT',complete=True,key_count=0,seconds=0.0,proof='Independent paid opening dial intersection empty; later feedback cannot repair an earlier emission.')
    from ortools.sat.python import cp_model as cp
    tick=time.monotonic();m,keys,aa,gg,pos=cp_model(d,ct,n,A);s=cp.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=seconds;s.parameters.random_seed=1143;s.parameters.search_branching=cp.AUTOMATIC_SEARCH
    found=[]
    class Capture(cp.CpSolverSolutionCallback):
        def on_solution_callback(self):found.append([self.Value(k) for k in keys])
    if all_keys:s.parameters.enumerate_all_solutions=True;st=s.Solve(m,Capture())
    else:st=s.Solve(m)
    if st==cp.INFEASIBLE:return dict(status='UNSAT',complete=True,key_count=0,seconds=time.monotonic()-tick)
    if st not in [cp.FEASIBLE,cp.OPTIMAL]:return dict(status='UNKNOWN_TIME',complete=False,seconds=time.monotonic()-tick)
    o=dict(status='SAT',complete=True,key_count=None,key=[s.Value(k) for k in keys],plaintext=[[s.Value(a) for a in row] for row in aa],unique=False,seconds=time.monotonic()-tick,selection='CP-SAT automatic search, seed1143,oneworker,firstlegalkey,noLMscore.')
    if all_keys:o.update(keys=sorted(found),enumeration_complete=st==cp.OPTIMAL)
    return o

def shortest_death_power(d,ct):
    if d['source']!='P':return shortest_death(d,ct)
    started=time.monotonic();lo,hi=0,sum(map(len,ct))
    if solve_power(d,ct)['status']!='UNSAT':return None
    def prefix(h):
        out=[]
        for row in ct:
            if h<=0:break
            out.append(row[:h]);h-=len(out[-1])
        return out
    while hi-lo>1:
        remain=10-(time.monotonic()-started)
        if remain<=0:return None
        mid=(lo+hi)//2;o=solve_power(d,prefix(mid),seconds=min(9,remain))
        if o['status']=='UNSAT':hi=mid
        elif o['status']=='SAT':lo=mid
        else:return None
    return hi

def development():
    from pd1143_drive_controls import enumerate_keys
    clock('stage3_automatic_solver_development_before');rows=[]
    for d in [x for x in DESIGNS if x['source']=='P']:
        small=d|dict(period=2,opening=2);rr=random.Random(1143293000+d['index']);pt=[[rr.randrange(2) for _ in range(5)] for b in range(2)];ct=literal(small,[1,3],pt,5,2);expected=enumerate_keys(small,ct,5,2);o=solve_power(small,ct,5,2,all_keys=True);actual=[] if o['status']=='UNSAT' else o['keys'];assert actual==expected
        fixture=read(G/f'outputs/fullkey_control_{d["id"]}.json');ct=fixture['ciphertext'];out=solve_power(d,ct);valid=out['status']=='SAT' and literal(d,out['key'],out['plaintext'])==ct
        if out['status']=='SAT':assert valid
        p=G/f'outputs/automatic_development_{d["id"]}.json';write(p,out);rows.append(dict(design=d['id'],tiny_complete_set_matches=True,fullsize_unknown_status=out['status'],literal_reencrypts=valid,seconds=out['seconds'],output=pin(p)))
        print('AUTOMATIC_DEVELOPMENT',d['id'],out['status'],round(out['seconds'],3),flush=True)
    write(R/'AUTOMATIC_DEVELOPMENT1143.json',dict(rows=rows,software_only=True,no_fresh_power_or_gate_credit=True,source='Already disclosed full-size random controls1143291000+index; no1143100000pilotinputgeneratedyet. Unknown solver receives only ciphertext; development controls are not blind fresh gates.'))
    clock('stage3_automatic_solver_development_complete')
if __name__=='__main__':development()
