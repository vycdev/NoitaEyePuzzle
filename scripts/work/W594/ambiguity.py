from draws import *
import subprocess
from collections import Counter
import time

def main():
    start=time.process_time()
    status={(i,j):s for i,j,s,_ in read(OUT/'classification.json')['rows']}
    data=''.join(f"{i} {j} {n} {rng_for('W594','ambiguity',i,j,n).getrandbits(64)}\n"
                 for i,j in status for n in (26,29))
    lines=subprocess.check_output([BULK/'ambiguity'],input=data,text=True).splitlines()
    result=[]
    hist=Counter()
    for line in lines:
        i,j,n,t,*flat=map(int,line.split())
        d=0
        if t:
            left=[]
            pos=0
            for m in LENGTHS:
                left.append([0]+flat[pos:pos+m-1])
                pos+=m-1
            assert pos==len(flat)
            a=(*running.PAIRS[i],0)
            b=(*running.PAIRS[j],0)
            wire=emit(left,a)
            packet_shape(wire)
            right=audit.invert(wire,b)
            assert emit(right,b)==audit.forward(left,a)==audit.forward(right,b)==wire
            assert audit.invert(wire,a)==left
            assert [running.restore(row,b[:2]) for row in running.ranks(wire)]==[r[1:] for r in right]
            assert max(map(max,left+right))<n
            d=hamming(left,right)
            assert d>20
        hist[n,status[i,j]=='yes',bool(t)]+=1
        result.append([i,j,n,t,d])
    assert len(result)==4032
    print(hist,min(r[-1] for r in result if r[-1]))
    write(OUT/'ambiguity.json',dict(cpu=time.process_time()-start,rows=result))

if __name__=='__main__':
    main()
