"""Exact numeric BLOCK3 naming checks by relabelling exhaustive tiny packets."""
from tc1159_controls import signature
from tc1159_models import *
from tc1159_runner import child

def main():
    old=read(ROOT/'results/tcdec_1154_20261106/CONTROLS1154.json');rows=[]
    for rr in old['packets']:
        i=rr['case'];p=read(ROOT/rr['input']['path']);expected=read(ROOT/rr['output']['path'])['keys'];rename=expected[0]['q'];n=p['n']
        newct=[[rename[y] for y in row] for row in p['ciphertext']];want=[]
        for k in expected:
            q=[None]*n
            for y in range(n):q[rename[y]]=k['q'][y]
            if all(y//3==q[y]//3 for y in range(n)):want.append(dict(T=k['T'],q=q,plaintext=k['plaintext']))
        packet=dict(p,ciphertext=newct,naming_model='BLOCK3',cap=120);ip=G/f'inputs/BLOCK3_control{i}.json';op=G/f'outputs/BLOCK3_control{i}.json';write(ip,packet)
        r,rec=child('tc1159_native',[ip,op],125,op,f'BLOCK3_control{i}')
        assert r['complete'] and set(map(signature,r['keys']))==set(map(signature,want)) and r['status']==('SAT' if want else 'UNSAT')
        for k in r['keys']:assert all(y//3==k['q'][y]//3 for y in range(n)) and physical(k['plaintext'],k['T'],k['q'],n,2)==newct
        rows.append(dict(case=i,status=r['status'],solutions=len(want),seconds=r['seconds'],input=pin(ip),output=pin(op),receipt=rec))
    write(R/'BLOCK3_CONTROLS1159.json',dict(status='PASS',exact_relabelled_key_sets=6,rows=rows));clock('stage1_block3_control_checkpoint')

if __name__=='__main__':main()
