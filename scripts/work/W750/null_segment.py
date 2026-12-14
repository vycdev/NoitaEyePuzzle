"""Follow-up 10. Run both full-menu nulls with physical certification of each hit."""
from collections import Counter
import json
from fractions import Fraction as F
import subprocess
from model import S, P, M, OUT, Budget, base, save, pop_shuffle, holds, POLICIES
from census import BIN


def replay(row):
    x,ok,a,k,h,f,m,s,u,v,d,*_=row
    assert ok==1
    t=F(u,v)
    y=x*pow(M,-d,P)%P
    lengths=[]
    for hold in holds(k,POLICIES[h]):
        y,l,seq=base.forward(y,82+(hold is not None),(t,(1-t)/2),f,hold)
        assert sorted(seq)==[j for j in range(82+(hold is not None)) if j!=hold]
        lengths.append(l)
    assert sum(lengths)+m-1+s==d and pop_shuffle(y,m,s)[0]==x
    assert pop_shuffle(x,83,0)[1]==bytes(base.deal(x)[-1])


def run(method):
    b=Budget()
    trials=json.loads((OUT/'null.json').read_text())['trials']
    source=''.join(f'{v}\n' for v,_ in [(S,None)]+trials)
    proc=subprocess.run([BIN/'null_segment',str(method)],input=source,text=True,
                         stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
    data=[list(map(int,line.split())) for line in proc.stdout.splitlines()]
    assert len(data)==1000 and data[0][:2]==[S,1]
    assert all(v[0]==x and (v[1]==1 or not orig) for (x,orig),v in zip(trials,data[1:]))
    for row in data:
        if row[1]==1:
            replay(row)
        b.report()
    counts=Counter(r[1] for r in data[1:])
    cpu=float(proc.stderr.split()[-1])
    assert cpu<1500
    print(method,counts,cpu,b.report(),flush=True)
    save('flex'+str(method),dict(counts=counts,cpu=cpu,time=b.report(),rows=data))
    return data


if __name__=='__main__':
    a,b=run(0),run(1)
    assert [row[:2] for row in a]==[row[:2] for row in b]
    print('agreement')
