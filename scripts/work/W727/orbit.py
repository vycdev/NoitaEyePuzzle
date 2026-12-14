"""Compile, validate and drive the two anchored traversals without selecting roots."""
import math
import os
import subprocess
from collections import Counter
from itertools import product
from random import Random
from model import *
from controls import forward

LOCAL = ROOT/'scripts/work/W727'
TMP.mkdir(exist_ok=True,parents=True)
os.environ.update(TMPDIR=str(TMP),CLANG_MODULE_CACHE_PATH=str(TMP/'modules'))
CYCLE = P-1


def build(name):
    exe = TMP/name
    flags = ['-DDIRECT'] if name=='direct' else []
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-Wextra',*flags,
                    str(LOCAL/'orbit.cpp'),'-o',str(exe)],check=True)
    return exe


def multiplicative_order():
    # W682/cycle.py order(), without unrelated directory creation at import.
    left = CYCLE
    residues = {}
    for q in (2,3,7,11,31,151,331):
        assert all(q%i for i in range(2,math.isqrt(q)+1))
        residues[q] = pow(16807,CYCLE//q,P)
        assert residues[q]!=1
        while left%q==0:
            left //= q
    assert left==1 and pow(16807,CYCLE,P)==1
    assert all(P%i for i in range(2,math.isqrt(P)+1))
    return residues


def batch(exe,jobs,progress=False):
    lines=[]
    for n,pack,length,tape,words in jobs:
        lines.append(f'{n} {int(pack)} {length} {len(tape)} {len(words)}')
        lines.append(' '.join(map(str,tape)))
        for w in words:
            lines.append(str(len(w))+' '+' '.join(map(str,w)))
    then = time.perf_counter()
    proc = subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    if progress:
        proc.stdin.write('\n'.join(lines)+'\n')
        proc.stdin.close()
        err=''
        for line in proc.stderr:
            err+=line
            print(line.rstrip(),flush=True)
        s=proc.stdout.read()
        assert proc.wait()==0,err
    else:
        s,err=proc.communicate('\n'.join(lines)+'\n')
        assert proc.returncode==0,err
    wall = time.perf_counter()-then
    rows = iter(s.splitlines())
    records=[]
    for n,pack,length,tape,words in jobs:
        m,roots,gap,bound,fallback,check,xor = map(int,next(rows).split())
        slots = list(map(int,next(rows).split()))
        raw = list(map(int,next(rows).split()))
        assert m==length==sum(slots) and roots==slots[words[0][0]] and raw[-1]==-1
        hist = dict(zip(raw[:-1:2],raw[1:-1:2]))
        assert sum(hist.values())==roots and gap<=LIMIT
        if not tape and length==CYCLE and not pack:
            start = scalar.deck(n)
            counts = Counter()
            # Number of states in each exact rational rounding cell.
            for j in range(83):
                lo = max(1,math.ceil((2*j-1)*P/164))
                hi = min(P-1,(2*j+1)*P//164)
                counts[start[j]] = hi-lo+1
            assert slots==[counts[i] for i in range(83)]
        records.append(dict(stop=n,pack=pack,length=m,roots=roots,max_gap=gap,bound=bound,
                            fallback=fallback,check=check,xor=xor,slots=slots,absent=hist))
    assert next(rows,None) is None
    return records,wall,float(err.split()[-1])


def oracle(tape,length,words):
    # Compare complete directed graph fingerprints and every missing edge count.
    tape = bytes(tape)
    expanded = tape*(2+length//len(tape)+max(map(len,words)))
    idx = Indexed(expanded)
    hist=Counter()
    check=xor=0
    mask=(1<<64)-1
    for i,x in enumerate(expanded[:length]):
        if x!=words[0][0]:
            continue
        rows=[0]*83
        for word in words:
            for a,j,m in trace(idx.event,i+1,x,word[1:]):
                rows[a]|=m
        g=undirected(rows)
        hist[3403-sum(map(pop,g))//2]+=1
        value = (i+1)*0x9e3779b97f4a7c15 & mask
        for row in rows:
            value = ((value^(row&mask))*0x100000001b3+(row>>64))&mask
        check=(check+value)&mask
        xor^=value
    return (dict(hist),check,xor)


def controls(exe):
    small=[]
    for t in product(range(3),repeat=5):
        if len(set(t))<3:
            continue
        for x in range(3):
            words = [(x,(x+1)%3,x,(x+2)%3),(x,(x+2)%3,(x+1)%3)]
            small.append((9,False,len(t),t,words))
    small += [(9,False,4,[0,0,0,1],[(0,1,0,1,0)]),
              (9,False,5,[0,1,2,0,2],[(2,0,1),(2,1,0)])]
    results,_,_ = batch(exe,small)
    for job,record in zip(small,results):
        _,_,length,tape,words=job
        assert oracle(tape,length,words)==(record['absent'],record['check'],record['xor'])
    rng = Random(727)
    texts = ['THE RIVER FLOWS BY THE SEA','TUULI PUHALTAA MERELLÄ']
    jobs=[]
    for n,pack,plain in product(STOPS,(False,True),texts):
        tape=independent(n,pack,70000)
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
        key=[i%30 for i in range(83)]
        rng.shuffle(key)
        word,ends=forward(tape,0,-1,list(map(alphabet.index,plain)),key)
        assert ends[-1]<len(tape)
        # Multiple slabs for the C++ generators, including the seam.
        jobs.append((n,pack,307200,[],[word]))
    full,_,_=batch(exe,jobs)
    for job,record in zip(jobs,full):
        n,pack,length,_,words=job
        tape=independent(n,pack,length+32768)
        assert [tape[:length].count(i) for i in range(83)]==record['slots']
        # A nonperiodic prefix is enough, check no event needs a wrap.
        assert (len(words[0])-1)*record['max_gap']<=32768 or all(
            list(trace(Indexed(tape).event,length,x,words[0][1:])) for x in [words[0][0]])
        # Avoid materializing repeated large tapes.
        hist,check,xor=finite_check(tape,length,words[0])
        assert (hist,check,xor)==(record['absent'],record['check'],record['xor'])
    return dict(periodic=len(small),plants=len(full),roots=sum(r['roots'] for r in results+full))


def finite_check(tape,length,word):
    idx=Indexed(tape)
    hist=Counter()
    check=xor=0
    mask=(1<<64)-1
    for i,x in enumerate(tape[:length]):
        if x!=word[0]:
            continue
        rows=[0]*83
        for a,j,m in trace(idx.event,i+1,x,word[1:]):
            rows[a]|=m
        # Count represented unordered pairs by subtracting duplicates.
        edges=0
        for y in set(word[1:]):
            edges+=pop(rows[y])
            for z in set(word[1:]):
                if z<y and rows[y]>>z&1 and rows[z]>>y&1:
                    edges-=1
        hist[3403-edges]+=1
        value=(i+1)*0x9e3779b97f4a7c15 & mask
        for row in rows:
            value=((value^(row&mask))*0x100000001b3+(row>>64))&mask
        check=(check+value)&mask
        xor^=value
    return dict(hist),check,xor


def main(name,mode):
    exe = build(name)
    order = multiplicative_order()
    if mode=='controls':
        record=controls(exe)
        save('check_'+name,dict(controls=record,order=order))
        print(record)
        return
    assert (OUT/('check_'+name+'.json')).exists()
    inputs = panels() if name=='indexed' else scalar.rows()
    words = [r[3:] for r in inputs[3:]]
    assert len(words)==6 and all(w[0]==49 for w in words)
    assert mode in ('replace','pack')
    pack = mode=='pack'
    jobs = [(n,pack,CYCLE,[],words) for n in (STOPS if pack else (9,82))]
    rows,wall,cpu = batch(exe,jobs,True)
    save(mode+'_'+name,dict(rows=rows,wall=wall,cpu=cpu))
    for row in rows:
        print(row['stop'],row['roots'],row['bound'],row['absent'])


if __name__=='__main__':
    main(*sys.argv[1:])
