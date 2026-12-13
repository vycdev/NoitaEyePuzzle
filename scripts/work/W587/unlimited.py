"""Sharp per-panel alphabet bounds, unrestricted word lengths."""
from alpha import *
OPEN=c.CDLL(str(BULK/'unlimited.dylib'))
OPEN.unlimited.restype=None
OPTIONS=RULES+('prefree','postfree')


def run(y,rule):
    a=(c.c_uint64*5)()
    mode=2 if 'free' in rule else int('5' in rule)
    OPEN.unlimited(y,len(y),mode,int('post' in rule),a)
    nodes,minimum,lo,hi,k=a
    mask=lo+(hi<<64)
    pairs=witness(y,len(y)+5,rule,mask,k)
    signs=sorted(v for v in set(y) if mask>>v&1)
    assert len(set(y))-len(signs)-len(pairs)==minimum
    return dict(nodes=nodes,complete=nodes<=300000000,best=minimum,signs=signs,finalLength=k,pairs=pairs)


def oracle(y,rule):
    n=len(y)
    m=n+5
    best=enumerate_letters(y,m,rule,0,0)
    for bits in range(1,1<<len(set(y))):
        mask=sum(1<<v for i,v in enumerate(sorted(set(y))) if bits>>i&1)
        for k in range(1,m+1):
            try:setup(y,m,rule,mask,k)
            except AssertionError:continue
            best=min(best,enumerate_letters(y,m,rule,mask,k))
    return best


def test():
    count=0
    for n in range(2,8):
        for row in product(range(3),repeat=n):
            if any(a==b for a,b in zip(row,row[1:])):continue
            for rule in OPTIONS:
                assert run(bytes(row),rule)['best']==oracle(bytes(row),rule)
                count+=1
    r=rng('unlimited',0)
    for i in range(100):
        y=bytes(r.sample(range(83),r.randint(5,8)))
        rule=OPTIONS[i%6]
        assert run(y,rule)['best']==oracle(y,rule)
        count+=1
    return count


if __name__=='__main__':
    t=perf_counter()
    small=test()
    print('tiny',small,flush=True)
    data={}
    for rule in OPTIONS:
        rows=[]
        for name,y in zip(PANELS,eyes()[0]):
            row=run(y,rule)
            print(name,rule,row['nodes'],row['best'],perf_counter()-t,flush=True)
            rows.append(row)
        data[rule]=rows
        dump('unlimited.json',dict(tiny=small,results=data,seconds=perf_counter()-t))
