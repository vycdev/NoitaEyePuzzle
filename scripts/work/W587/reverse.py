"""Replay lower bounds by reverse traversal."""
from unlimited import *
REV=c.CDLL(str(BULK/'reverse.dylib'))
REV.reverse_bound.restype=c.c_uint64


def check(y,rule,target):
    mode=2 if 'free' in rule else int('5' in rule)
    return REV.reverse_bound(y,len(y),mode,int('post' in rule),target)


if __name__=='__main__':
    t=perf_counter()
    r=rng('reverse',0)
    for i in range(500):
        n=r.randint(3,8)
        row=[]
        for j in range(n):
            row.append(r.choice(sorted(set(range(6))-set(row[-1:]))))
        y=bytes(row)
        rule=OPTIONS[i%6]
        v=oracle(y,rule)
        assert not check(y,rule,v+1)
        assert check(y,rule,v)
    results={}
    packet,_=eyes()
    for rule in OPTIONS:
        data=json.loads((OUT/'unlimited.json').read_text())['results']
        assert rule in data
        rows=[]
        for name,y,row in zip(PANELS,packet,data[rule]):
            nodes=check(y,rule,row['best'])
            print(rule,name,nodes,perf_counter()-t,flush=True)
            assert 0<nodes<=300000000
            rows.append(nodes)
        results[rule]=rows
        dump('reverse.json',dict(nodes=results,tiny=500,seconds=perf_counter()-t))
