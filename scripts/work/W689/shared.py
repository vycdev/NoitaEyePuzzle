"""Can one common value per clock fit every panel under the weighted model?"""
import ctypes as C
import itertools as it
import subprocess
from collections import Counter
from time import perf_counter
from ports import (DECK, GEN, Random, alphabet, frame, lib, prose, single, turns,
                   wires, write)

probe=C.CDLL(str(GEN/'probe.dylib'))
p,i,f=C.c_char_p,C.c_int,C.c_float
probe.checkDraw.argtypes=[p,p]+[i]*7+[f]*3
BANKS=[(30,True),(27,True),(37,False),(30,False),(27,False)]


def test(check=probe.checkDraw,clocks=48):
    # Physical lists and the scalar native sampler, no interval helpers.
    rng=Random(689)
    checks=Counter()
    for trial,(keep,(size,spread),strength) in enumerate(it.product(
            (0,1),BANKS,[0.,.5,1.,single(.131),single(.897)])):
        d,_=DECK[rng.randint(9,82)]
        start=rng.choice([1,3])
        L=size if size!=37 else 30
        a=alphabet(L,False)
        book=prose(L)
        spans=[rng.randint(20000,130000) for _ in range(9)]
        h=rng.randint(0,clocks-1)
        bank=turns(size,spread)
        rows=[frame(m,start)[-1:] for m in range(9)]
        for t in range(clocks):
            u=[0.,1.,single(rng.random())][t] if t<3 else single(rng.random())
            for m,row in enumerate(rows):
                x=a.index(book[spans[m]+t])
                r=bank[x]
                reduced=bytes(v for v in d[r:]+d[:r] if v!=row[-1])
                hist=row[1:] if keep else row[max(len(row)-h,1):]
                kept=[reduced.index(v) for v in hist if v in reduced]
                data=bytes(kept[-h:] if h else [])
                j=lib.sample82(data,len(data),strength,u)
                rows[m]+=bytes([reduced[max(j,0)]])
                checks['fallback_emissions']+=j<0
                checks['events']+=1
            for extra in (0,1):
                ret=check(d,b''.join(rows),9,t,keep,size,spread,max(0,h-extra),
                                    h+extra,max(0,strength-extra/32),
                                    min(1,strength+extra/32),u)
                assert ret==0,(ret,t,keep,spread,strength,u)
                checks['packet_clocks']+=1
        checks['packets']+=1
    # Same hole, disjoint required unweighted draws. Neither label is
    # accessible by fallback for the indicated short bank.
    assert check(bytes(range(83)),bytes([82,28,82,61]),2,0,1,27,0,
                           0,48,0.,1.,-1.)==3
    checks['disjoint']=1
    return checks


def main():
    before=perf_counter()
    checks=test()
    print(checks,flush=True)
    interim=perf_counter()
    raw,_=wires()
    stats=[]
    with subprocess.Popen([str(GEN/'shared')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        for stop in [9,82]+list(range(10,82)):
            d,_=DECK[stop]
            tick=perf_counter()
            for start,keep,(size,spread) in it.product([1,3],[True,False],BANKS):
                print(9,int(keep),48,size,int(spread),*d,file=proc.stdin)
                for line in raw:
                    print(*line[start-1:start+48],file=proc.stdin)
                proc.stdin.flush()
                vals=list(map(int,proc.stdout.readline().split()))
                assert len(vals)==54
                nodes,leaves,unresolved,depth,checks2,extra=vals[:6]
                hist={str(t+start):n for t,n in enumerate(vals[6:]) if n}
                assert sum(hist.values())==leaves
                stats.append([stop,start,int(keep),size,int(spread),nodes,leaves,unresolved,
                              depth,checks2,extra,hist])
            print(stop, sum(s[6] for s in stats[-20:]),sum(s[7]>0 for s in stats[-20:]),
                  round(perf_counter()-tick,3),flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    write('shared.json',dict(controls=checks,rows=stats,control_s=interim-before,
                            test_s=perf_counter()-interim,
                            fields='stop start keep size spread nodes leaves unresolved depth checks disagreements clocks'.split()))


if __name__=='__main__':
    main()
