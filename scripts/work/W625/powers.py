"""Family conditions only. No selection, plaintext reconstruction or backtracking."""
import json
import math
import subprocess
import time
from collections import Counter

from screen import BULK, LENGTHS, MENU, OUT, book, physical

laws=[(*key[:3],d) for key in MENU[::4] for d in range(1,83) if math.gcd(d,82)==1]
assert len(set(laws))==480


def test(inputs):
    block=[' '.join(map(str,(*key,len(w),*w))) for key,w in inputs]
    out=subprocess.check_output([BULK/'powers'],input='\n'.join(block)+'\n',text=True)
    records=[list(map(int,l.split())) for l in out.splitlines()]
    assert len(records)==len(block)
    for r in records:
        assert len(r)==8 and all(0<=r[k+1]<=r[k] for k in (0,1,2,4,5,6))
    return records


def known_cases():
    for lang in ['EN','FI']:
        rows=list(book(lang))
        for i,key in enumerate(laws):
            a,b,c,d=key
            text=rows[i%50][:LENGTHS[i%9]-1]
            for f in 'PC':
                p=i%83
                wire=[]
                for t,x in enumerate(text):
                    y=(a+b*pow(x-p,d,83)+t*c)%83
                    wire.append(y)
                    p=x if f=='P' else y
                yield key,wire
                edited=wire.copy()
                j=(i*17)%len(wire)
                edited[j]=(edited[j]+1+i%82)%83
                yield key,edited


def main():
    start=time.monotonic()
    checks=test(known_cases())
    assert len(checks)==3840
    for i,r in enumerate(checks):
        assert r[i%4//2*4+i%2]==0
    eyes=physical()[0]
    values=test((k,w) for k in laws for w in eyes)
    result={}
    for col in range(8):
        counts=Counter()
        bypanel=[0]*9
        minoutside=[135]*9
        for j in range(len(laws)):
            err=[r[col] for r in values[9*j:9*j+9]]
            viable=0
            for i,z in enumerate(err):
                minoutside[i]=min(minoutside[i],z)
                if z<=len(eyes[i])//10:
                    bypanel[i]+=1
                    viable+=1
            counts[viable]+=1
        result['PC'[col//4]+str(col%4)]=dict(viable_histogram=counts,
                                              viable_by_panel=bypanel,
                                              min_outside_bound=minoutside)
    result['seconds']=time.monotonic()-start
    print(result)
    (OUT/'powers.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()
