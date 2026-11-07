"""Exact replay of six frozen reduced packets, two faults, and rule mutant."""
from tc1157_models import *
from tc1157_runner import child

def signature(k):return tuple(map(tuple,k['T'])),tuple(k['q'])

def main():
    clock('stage1_controls_before');memory('stage1')
    old=read(ROOT/'results/tcdec_1154_20261106/CONTROLS1154.json');assert old['status']=='PASS'
    rows=[]
    for rr in old['packets']:
        for name in ('input','output'):assert pin(ROOT/rr[name]['path'])==rr[name]
        i=rr['case'];packet=read(ROOT/rr['input']['path']);expected=read(ROOT/rr['output']['path'])
        ip=G/f'inputs/control{i}.json';op=G/f'outputs/control{i}.json';write(ip,packet)
        got,rec=child('tc1157_native',[ip,op],packet['cap']+5,op,f'control{i}')
        passed=got['status']=='SAT' and got.get('complete') and set(map(signature,got['keys']))==set(map(signature,expected['keys']))
        row=dict(case=i,n=packet['n'],crib=rr['crib'],status=got['status'],exact_key_set_agreement=bool(passed),expected_solutions=len(expected['keys']),returned_solutions=len(got['keys']),seconds=got['seconds'],receipt=rec,input=pin(ip),output=pin(op));rows.append(row)
        write(R/'CONTROLS1157.json',dict(status='IN_PROGRESS',packets=rows))
        if not passed:
            failure=dict(status='FAILED_CONTROL',case=i,expected='SAT with complete identical key set',actual=got['status'],reason='The exact-control completion requirement was not met. A cap is UNKNOWN mathematically; the task explicitly requires stopping before development, plants, gate, or Eye access.',mathematical_counterexample=False if got['status']=='CAPPED' else None,case_receipt=row)
            write(R/'FAILED_CONTROL1157.json',failure)
            write(R/'CONTROLS1157.json',dict(status='FAILED_CONTROL',packets=rows,remaining_packets='NOT_RUN_STOP_RULE',faults='NOT_RUN_STOP_RULE',disabled_mutant='NOT_RUN_STOP_RULE',historical=pin(ROOT/'results/tcdec_1154_20261106/CONTROLS1154.json'),implementation=pin(ROOT/'scripts/tc1157_native.cpp')))
            print('FAILED_CONTROL',i,got['status'],flush=True)
            raise SystemExit(2)
        for key in got['keys']:assert physical(key['plaintext'],key['T'],key['q'],packet['n'],packet['a'])==packet['ciphertext']
        print('CONTROL',i,'PASS',len(got['keys']),got['seconds'],rss_mib(rec),flush=True)
    faults=[]
    for i,packet in enumerate([dict(n=5,a=2,cap=10,ciphertext=[[0],[1]],crib=[[0],[0]]),dict(n=5,a=2,cap=10,ciphertext=[[0,0]],crib=[[1,1]]),dict(n=5,a=2,cap=10,ciphertext=[[0,0]],crib=[[1,1]],disable_no_double=True)]):
        ip=G/f'inputs/fault_mutant{i}.json';op=G/f'outputs/fault_mutant{i}.json';write(ip,packet)
        got,rec=child('tc1157_native',[ip,op],12,op,f'fault_mutant{i}')
        expected='SAT' if i==2 else 'UNSAT';assert got['status']==expected,('FAILED_CONTROL_FAULT_MUTANT',i,got)
        faults.append(dict(case=i,status=got['status'],expected=expected,seconds=got['seconds'],receipt=rec,input=pin(ip),output=pin(op)))
    write(R/'CONTROLS1157.json',dict(status='PASS',packets=rows,faults=faults[:2],disabled_mutant=faults[2],historical=pin(ROOT/'results/tcdec_1154_20261106/CONTROLS1154.json'),historical_exhaustive_key_tuples=old['exhaustive_key_tuples'],implementation=pin(ROOT/'scripts/tc1157_native.cpp')))
    clock('stage1_controls_checkpoint',packets=6,faults=2,mutants=1)

def rss_mib(r):return r['peak_rss_bytes']/2**20

if __name__=='__main__':main()
