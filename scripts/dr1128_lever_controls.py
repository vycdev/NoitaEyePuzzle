"""Reduced fixed-P validation of the single allowed per-core speed lever."""
import sys
sys.dont_write_bytecode = True
from dr1128_solver import *
def main():
    clock('lever_controls_before');rows=[]
    for case in range(12):
        n=3 if case<4 else 5;A=1 if n==3 else 2;rng=random.Random(1128003000+case)
        D=rng.sample(range(1,n),A);P=permutation(D,n);sigma=rng.sample(range(n),n);q=rng.randrange(n)
        ct=encode(D,P,q,[[rng.randrange(A) for _ in range(5)] for _ in range(2)],sigma,2)
        if case%3==1:ct[0][1]=ct[0][0]
        fs=physical_facts(ct,n,2)
        if case%3==2:fs=fs[::3]
        for rung in ['G1','G2']:
            spec=dict(n=n,A=A,B=2,rung=rung,pin_P=P,facts=fs,labels=list(range(n)))
            ex,er=master(spec,f'lever_control{case}_{rung}_ex',30,'exhaustive')
            co,cr=master(dict(spec,speed_lever='per_core_pair_intersection'),f'lever_control{case}_{rung}_cp',30)
            expected='SAT' if ex['witnesses'] else 'UNSAT';ok=co['status']==expected
            rows.append(dict(case=case,seed=1128003000+case,rung=rung,exhaustive_survivors=len(ex['witnesses']),expected=expected,actual=co['status'],seconds=cr['seconds'],pass_=ok))
            write(R/'LEVER_CONTROLS1128.json',dict(status='RUNNING' if ok else 'FAILED_CONTROL',rows=rows));assert ok
    write(R/'LEVER_CONTROLS1128.json',dict(status='PASS',instances=12,rung_checks=24,rows=rows));clock('lever_controls_complete')
if __name__=='__main__':main()
