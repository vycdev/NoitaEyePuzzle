"""Full history/constant rectangle with per-leaf IEEE verification. No fitting."""
import ctypes as C
import subprocess
from collections import Counter
from time import perf_counter
from ports import (DECK, GEN, MOD, NAMES, Random, encode, frame, it, physical,
                   prose, single, states, turns, wires, write, alphabet)

proof=C.CDLL(str(GEN/'stress.dylib'))
p,i,f=C.c_char_p,C.c_int,C.c_float
proof.checkBox.argtypes=[p,p,i,i,i,i,C.c_bool,i,i,f,f,C.POINTER(C.c_ubyte)]


def box(deck,h,prev,y,z,keep,a,b,low,high):
    arr=(C.c_ubyte*83)()
    n=proof.checkBox(deck,h,len(h),prev,y,z,keep,a,b,low,high,arr)
    assert sum(v&1 for v in arr)==n
    return bytes(arr)


def test():
    rng=Random(689)
    summary=Counter()
    for trial in range(4096):
        d=bytes(rng.sample(range(83),83))
        h=bytes(rng.choices(range(83),k=rng.randrange(145)))
        prev=h[-1] if h else rng.randrange(83)
        keep=rng.choice([True,False])
        low=rng.choice([0.,single(rng.random()),.5,1.])
        high=rng.choice([low,single(rng.uniform(low,1.)),1.])
        a=rng.randrange(len(h)+1)
        b=rng.choice([a,rng.randrange(a,len(h)+1)])
        z=rng.choice([1,MOD-1,rng.randrange(1,MOD)])
        if trial<4:
            h=bytes(range(83))
            prev=82
            low=high=0.
            a=b=83
        if trial==4:
            h=bytes(range(1,83))
            prev=82
            low=high=0.
            a=b=82
            z=MOD-1
        images=[physical(d,prev,h if w else b'',w,keep,k,z) for w,k in
                [(a,high),(b,low),(rng.randint(a,b),single(rng.uniform(low,high)))]]
        for y in {img[rng.randrange(83)]%83 for img in images}|{prev}:
            got=box(d,h,prev,y,z,keep,a,b,low,high)
            for img in images:
                for r,v in enumerate(img):
                    if v%83==y:
                        assert got[r]&1
                        summary['contained']+=1
                        summary['fallbacks']+=v>=83
                        summary['zero_total']+=v>=166
                    if a==b and low==high and max(img)<166:
                        assert got[r]&1==int(v%83==y)
                        summary['point_checks']+=1
            summary['boxes']+=1
    # Deliberately use hidden letters from small banks. Each actual rotation
    # must occur in every relevant interval enclosure, even for widened boxes.
    for stop,start,size,keep,k in it.product([9,82],[1,3],[27,30],[True,False],
                                             [0.,1.,.5,single(.271),single(.996)]):
        a=alphabet(size,False)
        d,s=DECK[stop]
        off=rng.randrange(80000,130000)
        xs=[a.index(c) for c in prose(size)[off:off+104]]
        span=rng.randrange(1,105)
        spread=rng.choice([True,False])
        bank=turns(size,spread)
        line=encode((stop,span,keep,k,size,spread),frame(1,start),xs,True)
        for t,z in enumerate(states(s,len(xs))):
            j=start+t
            for wh,diff in ((0,0),(2,.015625)):
                row=box(d,line[start:j],line[j-1],line[j],z,keep,max(0,span-wh),
                        span+wh,max(0,k-diff),min(1,k+diff))
                assert row[bank[xs[t]]]&1
                summary['prose_checks']+=1
        summary['plants']+=1
    assert summary['fallbacks']>summary['zero_total']>0
    return summary


def run():
    before=perf_counter()
    checks=test()
    print(checks,flush=True)
    interim=perf_counter()
    _,lines=wires()
    keys='nodes leaves missing unsupported verified depth widest_H whole_K fingerprint'.split()
    results={}
    with subprocess.Popen([str(GEN/'proof')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        for stop,start,keep in it.product((9,82),(1,3),(True,False)):
            deck,s=DECK[stop]
            group={}
            for name,line in zip(NAMES+['shared'],[[v] for v in lines]+[lines]):
                # Shared test is needed only if no single panel suffices.
                if name=='shared' and any(v['unsupported']==0 for v in group.values()):
                    break
                print(len(line),int(keep),s,*deck,file=proc.stdin)
                for v in line:
                    print(len(v)-start,*v[start-1:],file=proc.stdin)
                proc.stdin.flush()
                vals=list(map(int,proc.stdout.readline().split()))
                assert len(vals)==len(keys)
                group[name]=dict(zip(keys,vals))
                print(stop,start,keep,name,vals[:6],round(perf_counter()-before,3),flush=True)
            results['/'.join(map(str,[stop,start,keep]))]=group
        proc.stdin.close()
        assert proc.wait()==0
    write('cover.json',dict(controls=checks,results=results,control_s=interim-before,
                            test_s=perf_counter()-interim))


if __name__=='__main__':
    run()
