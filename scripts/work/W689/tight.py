"""Exact binary32 prefix thresholds for synchronized draw feasibility."""
import ctypes as C
import itertools as it
import struct
import subprocess
from time import perf_counter
from ports import (DECK, GEN, Random, single, wires, write)
from shared import probe, test

lib=C.CDLL(str(GEN/'limits.dylib'))
lib.checkExact.argtypes=probe.checkDraw.argtypes
lib.cutoff.argtypes=[C.POINTER(C.c_float),C.c_int]


def controls():
    checks=test(lib.checkExact)
    rng=Random(689)
    def accept(row,n):
        residual=struct.unpack('f',struct.pack('I',n))[0]
        for p in row:
            if p>=residual:
                return True
            residual=single(residual-p)
        return False

    for j in range(2048):
        n=rng.randrange(1,83)
        weights=[rng.choice([0.,single(1/82),single(2**rng.randint(-30,-5)),single(rng.random()/n)]) for _ in range(n)]
        found=lib.cutoff((C.c_float*n)(*weights),n)
        # Entire positive range up to four covers these random vectors.
        low,high=0,0x40800000
        assert not accept(weights,high)
        while high-low>1:
            mid=(low+high)//2
            if accept(weights,mid): low=mid
            else: high=mid
        assert found==low
    return dict(checks,bisections=2048)


def main():
    before=perf_counter()
    checks=controls()
    print(checks,flush=True)
    interim=perf_counter()
    _,lines=wires()
    stats=[]
    with subprocess.Popen([str(GEN/'tight')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        for stop in [9,82]+list(range(10,82)):
            for start,keep,size in it.product([1,3],[True,False],[30,27]):
                ts=perf_counter()
                print(int(keep),size,*DECK[stop][0],file=proc.stdin)
                for line in lines:
                    print(*line[start-1:start+48],file=proc.stdin)
                proc.stdin.flush()
                vals=list(map(int,proc.stdout.readline().split()))
                assert len(vals)==54
                hist={str(start+t):n for t,n in enumerate(vals[6:]) if n}
                assert sum(hist.values())==vals[1]
                stats.append([stop,start,int(keep),size,*vals[:6],hist])
                if stop==9:print(stats[-1][:10],round(perf_counter()-ts,2),flush=True)
            print(stop,sum(r[6] for r in stats[-8:]),sum(r[7] for r in stats[-8:]),
                  round(perf_counter()-interim,2),flush=True)
            # Checkpoint by whole stop. A partial checkpoint never completes
            # the full menu. Count rows in the final report.
            write('tight.json',dict(controls=checks,rows=stats,control_s=interim-before,
                  test_s=perf_counter()-interim,
                  fields='stop start keep size nodes leaves open compatible depth exact_checks clocks'.split()))
        proc.stdin.close()
        assert proc.wait()==0


if __name__=='__main__':
    main()
