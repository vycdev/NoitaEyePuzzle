from draws import *
import subprocess
from collections import Counter
import time

def main():
    start=time.process_time()
    bad=[(i,j,n) for i,j,n,t,d in read(OUT/'ambiguity.json')['rows'] if not t]
    data=''.join(f"{i} {j} {n} {rng_for('W594','loops',i,j,n).getrandbits(64)}\n" for i,j,n in bad)
    raw=subprocess.check_output([BULK/'loops'],input=data,text=True)
    rows=[]
    for line in raw.splitlines():
        i,j,n,count,pool,*flat=map(int,line.split())
        dist=0
        if flat:
            assert len(flat)==1018
            x=[]
            for m in LENGTHS:
                x.append([0]+flat[:m-1])
                del flat[:m-1]
            a,b=(*running.PAIRS[i],0),(*running.PAIRS[j],0)
            w=audit.forward(x,a)
            packet_shape(w)
            y=[[0]+running.restore(r,b[:2]) for r in running.ranks(w)]
            assert emit(x,a)==emit(y,b)==audit.forward(y,b)==w
            assert y==audit.invert(w,b) and x==audit.invert(w,a)
            assert max(map(max,x+y))<n
            dist=hamming(x,y)
            assert dist>20
        rows.append([i,j,n,count,pool,dist])
    assert [tuple(r[:3]) for r in rows]==bad
    print(Counter((r[2],bool(r[-1])) for r in rows))
    write(OUT/'loops.json',dict(cpu=time.process_time()-start,rows=rows))

if __name__=='__main__':
    main()
