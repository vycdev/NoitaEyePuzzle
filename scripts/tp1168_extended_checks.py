"""Known-naming modes checked against the same complete1165 reduced key sets."""
from tp1168_checks import *

def main():
    rows=[]
    for i,(n,mode) in enumerate([(4,'full'),(4,'none'),(5,'full'),(5,'two'),(6,'full'),(6,'full')]):
        key=uniform_key(1165000100+i,n,2,2);pt=[[0]*n,[1]+[0]*n,[0,1,1,0,1,0]*2];ct=physical(pt,key['T'],key['q'],n,2)
        for rung in ('A','N'):
            crib=pt if rung=='A' else [[] for r in pt];want,tuples=expected(ct,crib,n);want={s for s in want if s[1]==tuple(key['q'])}
            for cap in (120,600):
                got,rec=child('TCPATH',dict(n=n,a=2,radius=2,ciphertext=ct,crib=crib,fixed_q=key['q'],enumerate_all=True,cap=cap),f'extended_{rung}_{i}_{cap}')
                if got['status']!='CAPPED':break
            passed=got['status']=='SAT' and got.get('complete') and set(map(sig,got['keys']))==want
            rows.append(dict(case=i,rung=rung,expected=len(want),returned=len(got['keys']),passed=passed,receipt=rec));assert passed,rows[-1]
    for i,n in [(0,4),(2,5),(4,6)]:
        key=uniform_key(1165000100+i,n,2,2);pt=[[0]*n,[1]+[0]*n,[0,1,1,0,1,0]*2];ct=physical(pt,key['T'],key['q'],n,2);crib=[[row[0],None] for row in pt]
        base,tuples=expected(ct,[[] for row in ct],n);want=set()
        for T,q in base:
            text=decode(ct,pulls(T,n),list(q),n,2)
            if all(text[b][0]==row[0] for b,row in enumerate(crib)):want.add((T,q))
        for cap in (120,600):
            got,rec=child('TCPATH',dict(n=n,a=2,radius=2,ciphertext=ct,crib=crib,enumerate_all=True,cap=cap),f'extended_blank_{i}_{cap}')
            if got['status']!='CAPPED':break
        passed=got['status']=='SAT' and got.get('complete') and set(map(sig,got['keys']))==want
        rows.append(dict(case=i,rung='BLANK_MASK',expected=len(want),returned=len(got['keys']),passed=passed,receipt=rec));assert passed,rows[-1]
    write(R/'EXTENDED_CONTROLS1168.json',dict(status='PASS',complete_key_sets=len(rows),known_naming_sets=12,blank_mask_sets=3,rows=rows))
if __name__=='__main__':main()
