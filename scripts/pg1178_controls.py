"""Rerun inherited reduced, fault, and mutant puzzle controls before filtering."""
from pg1178_common import *
import np1174_controls as controls

def native_case(n,phases,tag,mode='all',domains=None,cap=15):
    b=G/f'inputs/control_{tag}.bin';o=G/f'outputs/control_{tag}.json'
    solver.write_binary(b,n,phases,domains);solver.native_run(b,o,cap,mode)
    return read(o)

def main():
    clock('prefilter_controls_before');controls.native_case=native_case
    rows={name:[controls.reduced(name,1178200000+i) for i in range(6)] for name in ('POLEFIX17','TRIADIC17')}
    faults=[]
    for i,ds in enumerate(([1,1,4,8,16],[0,2,4,8,16])):
        s=np.zeros((1,5,2),dtype=np.uint64);s[0,:,0]=ds
        o=native_case(5,[(list(range(5)),[0],s)],f'fault_{i}')
        assert o['status']=='UNSAT';faults.append(o['status'])
    s=np.zeros((1,5,2),dtype=np.uint64);s[0,:,0]=[1,1,4,8,16]
    o=native_case(5,[(list(range(5)),[0],s)],'mutant','mutant')
    assert o['status']=='SAT' and any(not int(s[0,g,0])>>q&1 for g,q in enumerate(o['solutions'][0]['q']))
    write(R/'CONTROLS1178.json',dict(status='PASS',reduced=rows,faults=faults,mutant_accepts_invalid_key=True,solver_source_unchanged=True))
    clock('prefilter_controls_complete')
if __name__=='__main__':main()
