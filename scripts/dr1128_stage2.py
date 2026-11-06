"""Committed certified core union only; no full Eye packet access."""
import sys
sys.dont_write_bytecode = True
from dr1128_controls import loadcores
from dr1128_solver import *
def main():
    clock('stage2_before');assert read(R/'CONTROLS1128.json')['status']=='PASS'
    _,fs=loadcores();rows=[]
    write(R/'CORE_UNION_PROTOCOL1128.json',dict(order=['G2','G1'],facts=len(fs),cp_cap=360,z3_confirmation_cap=180,shrink_budget=120,max_witness_codebooks=8,scope='A single shared naming/reset/permutation for the union, interpreted under the new rung charts, never the old step/chart constants. Timeouts mean UNKNOWN.'))
    checkpoint('stage2 freeze certified-core union budgets before calls')
    for rung in ['G2','G1']:
        clock('stage2_rung_before',rung=rung)
        spec=dict(n=83,A=27,B=9,rung=rung,facts=fs)
        o,rec=master(spec,f'union_{rung}_cp',360)
        row=dict(rung=rung,facts=len(fs),master=o,child_receipt=pin(G/f'outputs/union_{rung}_cp.child.json'),verdict='CAPPED',shrunk_core_size=None)
        if o['status']=='SAT':
            row['verdict']='SAT';row['witness_codebooks']=[w['P'][1:28] for w in o['witnesses']]
        elif o['status']=='UNSAT':
            z,zr=master(spec,f'union_{rung}_z3',180,'z3');row['second_checker']=z
            if z['status']=='UNSAT':
                row['verdict']='CLASS_DEAD_BY_CORES';sub=fs
                # A bounded greedy shrink, only independently reconfirmed at end.
                start=time.monotonic()
                for k in range(2):
                    if time.monotonic()-start>=90:break
                    proposal=[f for i,f in enumerate(sub) if i%2!=k]
                    a,ar=master(dict(spec,facts=proposal),f'union_{rung}_shrink{k}',30)
                    if a['status']=='UNSAT':sub=proposal
                a,ar=master(dict(spec,facts=sub),f'union_{rung}_finalz3',30,'z3')
                if a['status']=='UNSAT':row['shrunk_core']=sub;row['shrunk_core_size']=len(sub)
                else:row['shrunk_core']=fs;row['shrunk_core_size']=len(fs)
                row['uses_step_values']='Only existential membership in the unknown27 nonzero steps; no fixed numerical codebook values.'
        rows.append(row);write(R/'CORE_UNION1128.json',dict(rows=rows,Eye_packet_imports=0));clock('stage2_rung_complete',rung=rung,verdict=row['verdict']);checkpoint('stage2 '+rung+' core-union verdict')
    clock('stage2_complete');checkpoint('stage2 complete core-union arm')
if __name__=='__main__':main()
