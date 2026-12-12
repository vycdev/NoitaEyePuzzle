"""A certified lower bound on null frequency of four-copy radius-three explanations."""
from widthcert import *
from math import comb
from contextlib import redirect_stdout
from io import StringIO


def replay(x,m,rec):
    shape=rec['shape']
    w=len(shape)
    assert w in W and len(set(shape))==w-5 and max(Counter(shape).values())==2
    assert no_doubles(shape)
    assert len(set(leg['panel'] for leg in rec['legs']))==4
    for leg in rec['legs']:
        i=PANELS.index(leg['panel'])
        s=leg['start']
        assert not leg['omitted'] and s>=24 and s+w<=len(x[i])
        assert all(j not in m[i] for j in range(s,s+w))
        y=x[i][s:s+w]
        z=bytes(leg['labels'][j] for j in shape)
        assert bij(shape,z) and sum(a!=b for a,b in zip(y,z))<=3


def bound(k,n):
    if k==0:
        return 0
    lo,hi=0.,1.
    for _ in range(60):
        p=(lo+hi)/2
        if sum(comb(n,j)*p**j*(1-p)**(n-j) for j in range(k,n+1))<.05:
            lo=p
        else:
            hi=p
    return lo


def case(rows,mask,k):
    x=draw(rows,mask,rng('cost-N',k))
    for w in W:
        with redirect_stdout(StringIO()):
            rec=build(x,mask,w,0)
        if rec:
            replay(x,mask,rec)
            return [w,hashlib.sha256(json.dumps(rec,sort_keys=True).encode()).hexdigest()]
    return [0,None]


def tests():
    a=bytes(range(13))+bytes(range(5))
    rows=[bytes(range(24))+a for _ in range(4)]
    m=[set(range(24)) for _ in rows]
    replay(rows,m,build(rows,m,18,0))
    rows[-1]=bytes(range(42))
    assert not build(rows,m,18,0)
    assert abs(bound(999,999)-.05**(1/999))<1e-12


def main():
    start=time.perf_counter()
    rows,_,m=inputs()
    tests()
    parts,offset=map(int,sys.argv[1:])
    records={}
    for k in range(offset,999,parts):
        records[k]=case(rows,m[1],k)
        if len(records) in (1,5,10) or len(records)%50==0:
            print(len(records),Counter(v[0] for v in records.values()),time.perf_counter()-start,flush=True)
    data=dict(records=records,seconds=time.perf_counter()-start)
    (OUT/f'cost{offset}.json').write_text(json.dumps(data,indent=1)+'\n')
    print(data['seconds'])


if __name__=='__main__':
    main()
