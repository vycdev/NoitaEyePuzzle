"""Exact encoding race controls: caps prompt retry, never mathematical failure."""
from tc1159_models import *
from tc1159_runner import child

def signature(k):return tuple(map(tuple,k['T'])),tuple(k['q'])

def main():
    clock('stage1_controls_before');memory('stage1')
    old=read(ROOT/'results/tcdec_1154_20261106/CONTROLS1154.json');assert old['status']=='PASS'
    engine=sys.argv[1] if len(sys.argv)>1 else 'E1';rows=[];cap_only=False
    for rr in old['packets']:
        for name in ('input','output'):assert pin(ROOT/rr[name]['path'])==rr[name]
        i=rr['case'];packet=read(ROOT/rr['input']['path']);expected=read(ROOT/rr['output']['path'])
        attempts=[];passed=False
        for cap in (120,600):
            clock('stage1_control_before',encoding=engine,case=i,cap=cap)
            ip=G/f'inputs/{engine}_control{i}_{cap}.json';op=G/f'outputs/{engine}_control{i}_{cap}.json';write(ip,dict(packet,cap=cap))
            got,rec=child('tc1159_native',[ip,op],cap+5,op,f'{engine}_control{i}_{cap}')
            passed=got['status']=='SAT' and got.get('complete') and set(map(signature,got['keys']))==set(map(signature,expected['keys']))
            for key in got['keys']:
                assert legal(key['T'],packet['n'],packet['a']) and physical(key['plaintext'],key['T'],key['q'],packet['n'],packet['a'])==packet['ciphertext']
            row=dict(case=i,n=packet['n'],crib=rr['crib'],status=got['status'],exact_key_set_agreement=bool(passed),expected_solutions=len(expected['keys']),returned_solutions=len(got['keys']),seconds=got['seconds'],nodes=got.get('nodes'),receipt=rec,input=pin(ip),output=pin(op));attempts.append(row)
            write(R/f'CONTROLS_{engine}_1159.json',dict(status='IN_PROGRESS',packets=rows,current=attempts))
            print('CONTROL',engine,i,cap,got['status'],bool(passed),got['seconds'],rec['peak_rss_bytes']/2**20,flush=True)
            if got['status']!='CAPPED':break
        rows.append(dict(case=i,passed=bool(passed),attempts=attempts))
        if not passed:
            if got['status']=='CAPPED':cap_only=True
            else:
                write(R/f'CONTROLS_{engine}_1159.json',dict(status='FAILED_CONTROL',packets=rows,remaining='NOT_RUN_THIS_ENCODING_WRONG_VERDICT_OR_KEYSET'))
                return
    faults=[]
    for i,packet in enumerate([dict(n=5,a=2,ciphertext=[[0],[1]],crib=[[0],[0]]),dict(n=5,a=2,ciphertext=[[0,0]],crib=[[1,1]]),dict(n=5,a=2,ciphertext=[[0,0]],crib=[[1,1]],disable_no_double=True)]):
        expected='SAT' if i==2 else 'UNSAT';attempts=[]
        for cap in (120,600):
            ip=G/f'inputs/{engine}_fault{i}_{cap}.json';op=G/f'outputs/{engine}_fault{i}_{cap}.json';write(ip,dict(packet,cap=cap))
            got,rec=child('tc1159_native',[ip,op],cap+5,op,f'{engine}_fault{i}_{cap}')
            attempts.append(dict(case=i,status=got['status'],expected=expected,seconds=got['seconds'],receipt=rec,input=pin(ip),output=pin(op)))
            if got['status']!='CAPPED':break
        faults.append(dict(case=i,attempts=attempts))
        if got['status']=='CAPPED':cap_only=True
        elif got['status']!=expected:
            write(R/f'CONTROLS_{engine}_1159.json',dict(status='FAILED_CONTROL',packets=rows,faults=faults));return
        for key in got['keys']:assert legal(key['T'],5,2,disabled=i==2) and physical(key['plaintext'],key['T'],key['q'],5,2)==packet['ciphertext']
    result=dict(status='CAP_ONLY' if cap_only else 'PASS',packets=rows,faults=faults,historical=pin(ROOT/'results/tcdec_1154_20261106/CONTROLS1154.json'),historical_exhaustive_key_tuples=old['exhaustive_key_tuples'],implementation=pin(ROOT/'scripts/tc1159_e1.cpp'))
    write(R/f'CONTROLS_{engine}_1159.json',result);clock('stage1_controls_checkpoint',encoding=engine,status=result['status'])

if __name__=='__main__':main()
