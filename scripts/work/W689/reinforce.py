"""Extend width test to all stops and finite reinforcing factors."""
import ctypes as C
import itertools as it
import json
import struct
import subprocess
from collections import Counter
from time import perf_counter
from ports import (DECK, GEN, MOD, OUT, Random, physical, single, wires, write)
from cover import box


def controls():
    rng=Random(689)
    checks=Counter()
    for trial in range(4096):
        d=bytes(rng.sample(range(83),83))
        z=rng.randrange(1,MOD)
        keep=rng.choice([True,False])
        h=bytes(rng.choices(range(83),k=rng.randrange(1,125)))
        a=rng.randrange(len(h)+1)
        b=rng.choice([a,rng.randrange(a,len(h)+1)])
        low=single(2**rng.uniform(0,4))
        high=rng.choice([low,single(low*2**rng.uniform(0,1))])
        if trial<1024:
            h=bytes(rng.sample(range(83),2))
            low=single(2.**(trial%128))
            high=single(low*2) if trial%128!=127 else struct.unpack('f',struct.pack('I',0x7f7fffff))[0]
            a,b=2,120
        prev=h[-1]
        images=[physical(d,prev,h if w else b'',w,keep,k,z) for w,k in
                [(a,low),(b,high),(rng.randint(a,b),single(rng.uniform(low,high)))]]
        for y in {img[rng.randrange(83)]%83 for img in images}|{prev}:
            got=box(d,h,prev,y,z,keep,a,b,low,high)
            for img in images:
                for r,v in enumerate(img):
                    if v%83==y:
                        assert got[r]&1
                        checks['contained']+=1
                    if a==b and low==high:
                        assert got[r]&1==int(v%83==y)
                        checks['point_checks']+=1
            checks['boxes']+=1
    return checks


def main():
    before=perf_counter()
    checks=controls()
    print(checks,flush=True)
    interim=perf_counter()
    raw,other=wires()
    data=[]
    # Credit counts must agree with the first and separately registered
    # suppression-only cover at both primary stops.
    primary=json.loads((OUT/'cover.json').read_text())['results']
    with subprocess.Popen([str(GEN/'reinforce')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as inc, \
         subprocess.Popen([str(GEN/'proof')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as dec:
        for stop in [9,82]+list(range(10,82)):
            ts=perf_counter()
            deck,s=DECK[stop]
            for start,keep in it.product([1,3],[True,False]):
                row=[stop,start,int(keep)]
                for proc,line in [(dec,other[0]),(inc,raw[0])]:
                    if proc is dec:
                        print(1,file=proc.stdin)
                    print(int(keep),s,*deck,len(line)-start,*line[start-1:],file=proc.stdin,flush=True)
                    vals=list(map(int,proc.stdout.readline().split()))
                    assert len(vals)==9
                    if proc is dec and stop in (9,82):
                        old=primary[f'{stop}/{start}/{keep}']['E1']
                        assert vals==list(old.values())
                    row.extend(vals)
                data.append(row)
            print(stop,sum(r[6] for r in data[-4:]),sum(r[15] for r in data[-4:]),
                  round(perf_counter()-ts,3),flush=True)
            write('reinforce.json',dict(controls=checks,rows=data,control_s=interim-before,
                  test_s=perf_counter()-interim,
                  fields='stop start keep'.split()+[f'{prefix}_{k}' for prefix in ('dec','inc')
                  for k in 'nodes leaves missing unsupported verified depth widest_H whole_K fingerprint'.split()]))
        for proc in (inc,dec):
            proc.stdin.close()
            assert proc.wait()==0


if __name__=='__main__':
    main()
