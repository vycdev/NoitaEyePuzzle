import ctypes as ct
import time, json, itertools as it
from bisect import bisect_left
from test import OUT, inputs, frame, rng
from extend import bwt,mtf

lib=ct.CDLL('generated/work_W580/replace_fix.so')
lib.replace_cell.argtypes=[ct.c_char_p,ct.c_int,ct.c_ubyte,ct.c_char_p]

def replace(x,k):
    buf=ct.create_string_buffer(len(x))
    n=lib.replace_cell(x,len(x),2*k+1,buf)
    return list(buf.raw[:n])

def check(x,k):
    order=sorted(range(len(x)),key=x.__getitem__)
    m=bisect_left(sorted(x),2*k+1)
    hits=[]
    for i,g in enumerate(order):
        perm=order.copy()
        del perm[i]
        perm.insert(m-(i<m),g)
        r=perm[0]
        n=1
        while r:
            r=perm[r]
            n+=1
        if n==len(x): hits.append(g)
    assert sorted(hits)==replace(x,k)
    return sorted(hits)

def controls():
    for n,k in it.product(range(1,6),range(4)):
        expected={}
        for w in it.product((2,4,6),repeat=n-1):
            x,g=bwt(bytes(w),k)
            for v in (2,4,6):
                col=x[:g]+bytes([v])+x[g:]
                expected.setdefault(col,[]).append(g)
        for t in it.product((2,4,6),repeat=n):
            assert check(bytes(t),k)==sorted(expected.get(bytes(t),[]))
    for i in range(24):
        r=rng('replacement',i)
        k=r.randrange(84)
        v=2*r.randint(1,83)
        for n in (98,102,117,101,136,123,118,119,113):
            x,g=bwt(bytes(2*r.randint(1,83) for _ in range(n-1)),k)
            y=x[:g]+bytes([v])+x[g:]
            coded=mtf(bytes(a//2 for a in y),i%3,True)
            assert bytes(a*2 for a in mtf(coded,i%3))==y
            assert g in check(y,k)

if __name__=='__main__':
    start=time.perf_counter()
    controls()
    bodies,raw,_=inputs()
    rows=[]
    for p,d,r in it.product(range(3),range(2),range(2)):
        cols=[bytes(2*v for v in mtf(frame(b,(d,r,0)),p)) for b in bodies]
        grid=[]
        scores=[]
        for k in range(84):
            row=[check(x,k) for x in cols]
            grid.append(row)
            values=[{x[g]//2-1 for g in gs} for x,gs in zip(cols,row)]
            scores.append([sum(map(bool,row)),max(sum(q in s for s in values) for q in range(83)),
                           sum(v in s for v,s in zip(raw,values)),sum(v in gs for v,gs in zip(raw,row))])
        maxima=list(map(max,zip(*scores)))
        print(p,d,r,maxima,flush=True)
        rows.append(dict(pdr=[p,d,r],maxima=maxima,grid=grid))
    report=dict(seconds=time.perf_counter()-start,rows=rows)
    (OUT/'replace.json').write_text(json.dumps(report,separators=(',',':')))
    print(report['seconds'])
