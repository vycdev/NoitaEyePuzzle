from draws import *
from collections import Counter
import time


def check(key, rival, x):
    y=running.restore(running.mix(x,key),rival)
    assert max(y)<29 and y[-1]!=x[-1]
    wire=emit([[0]+x],(*key,0))
    assert wire==audit.forward([[0]+y],(*rival,0))
    assert audit.invert(wire,(*rival,0))==[[0]+y]
    p,q=list(range(82)),list(range(82))
    for i,(u,v) in enumerate(zip(x,y),1):
        assert p[u]==q[v]
        a=(key[0]*u+key[1])%82
        b=(rival[0]*v+rival[1])%82
        p[u],p[a]=p[a],p[u]
        q[v],q[b]=q[b],q[v]
        assert (p==q)==(i==len(x))
    return y


def main():
    start=time.process_time()
    rows=[]
    for line in (BULK/'paths.txt').read_text().splitlines():
        a,b,count,*x=map(int,line.split())
        r,s=running.PAIRS[a],running.PAIRS[b]
        y=check(r,s,x) if x else []
        if y:
            assert check(s,r,y)==x
        rows.append([a,b,count,x,y])
    assert [(a,b) for a,b,*_ in rows]==[(i,j) for i in range(64) for j in range(i+1,64)]
    hist=Counter(len(x) for a,b,c,x,y in rows)
    print(hist,max(r[2] for r in rows),next((r for r in rows if r[3]),None))
    write(OUT/'rejoin.json',dict(cpu=time.process_time()-start,hist=hist,rows=rows))


if __name__=='__main__':
    main()
