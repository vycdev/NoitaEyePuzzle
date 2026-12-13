"""Unique marker participates in the MTF state update."""
import ctypes as ct
import itertools as it
import time, json
from test import OUT, inputs, frame, rng
from replay import cycles, invert

lib=ct.CDLL('generated/work_W580/post.so')
lib.post.argtypes=[ct.c_char_p]+[ct.c_int]*4+[ct.c_char_p]*2

def post(w,a,k,desc):
    g,r=(ct.create_string_buffer(len(w)+1) for _ in range(2))
    hits=lib.post(w,len(w),a,k,desc,g,r)
    return list(zip(g.raw[:hits],r.raw[:hits]))

def send(s,a,k,desc):
    u=list(s)+[k]
    last=[row[-1] for row in sorted(u[i:]+u[:i] for i in range(len(u)))]
    table=list(range(a+1))[::-1 if desc else 1]
    wire=[]
    for c in last:
        rank=table.index(c)
        if c==k: pair=(len(wire),rank)
        else: wire.append(rank)
        table.remove(c)
        table.insert(0,c)
    return bytes(wire),pair

def replay(w,a,k,desc):
    # Track only marker's rank. The other symbols retain their
    # relative order when the missing rank is processed.
    ok=[]
    legal=0
    for g in range(len(w)+1):
        m=a-k if desc else k
        compact=[]
        for i in range(len(w)+1):
            if i==g:
                omitted=m
                m=0
                continue
            r=w[i-(i>g)]
            if r==m: break
            compact.append(r-(r>m))
            m+=r>m
        else:
            legal+=1
            rest=list(range(a+1))
            rest.remove(k)
            if desc: rest.reverse()
            last=[]
            for r in compact:
                last.append(rest.pop(r))
                rest.insert(0,last[-1])
            last.insert(g,k)
            if len(cycles(last))==1:
                s=invert(last,g)
                assert send(s,a,k,desc)==(w,(g,omitted))
                ok.append((g,omitted))
    return ok,legal

def controls():
    tested=0
    for n,k,desc in it.product(range(6),range(4),range(2)):
        expect={}
        for s in it.product([v for v in range(4) if v!=k],repeat=n):
            w,pair=send(s,3,k,desc)
            expect.setdefault(w,[]).append(pair)
        for w in map(bytes,it.product(range(4),repeat=n)):
            assert post(w,3,k,desc)==sorted(expect.get(w,[]))==replay(w,3,k,desc)[0]
            tested+=1
    for i in range(24):
        r=rng('post',i)
        k=r.randrange(84)
        desc=i%2
        for n in (98,102,117,101,136,123,118,119,113):
            s=[v+(v>=k) for v in r.choices(range(83),k=n)]
            w,pair=send(s,83,k,desc)
            assert pair in post(w,83,k,desc)==replay(w,83,k,desc)[0]
    return tested

def main():
    start=time.perf_counter()
    tested=controls()
    print('tiny wires',tested,flush=True)
    bodies,raw,_=inputs()
    rows=[]
    for d,r,desc in it.product(range(2),repeat=3):
        grid=[]
        legal=0
        for k in range(84):
            row=[]
            for b in bodies:
                w=bytes(v-1 for v in frame(b,(d,r,0)))
                hits=post(w,83,k,desc)
                independent,count=replay(w,83,k,desc)
                assert hits==independent
                legal+=count
                row.append(hits)
            grid.append(row)
        counts=[[sum(map(bool,row))]+[sum(any(t[j]==v for t in h) for h,v in zip(row,raw))
                                     for j in (0,1)] for row in grid]
        maxima=list(map(max,zip(*counts)))
        print(d,r,desc,maxima,legal,flush=True)
        rows.append(dict(drop=d,reverse=r,desc=desc,maxima=maxima,legal=legal,grid=grid))
    report=dict(seconds=time.perf_counter()-start,tiny=tested,rows=rows)
    (OUT/'post.json').write_text(json.dumps(report,separators=(',',':')))
    print(report['seconds'])

if __name__=='__main__': main()
