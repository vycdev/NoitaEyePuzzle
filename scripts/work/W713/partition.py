"""Linear necessary tests for an actual pairing/tripling of the late L=8 profiles."""
from collections import Counter
import ctypes as C
from itertools import product
from random import Random
from time import perf_counter,process_time
import sys
import subprocess
import os

import controls
import feature
import frames
import run

LIB = C.CDLL(str(frames.ROOT/'generated/work_W713/partition.dylib'))
LIB.partition_test.argtypes = [C.c_int]*4+[C.c_char_p,C.c_double,C.POINTER(C.c_uint64)]
LIB.partition_test.restype = C.c_int


def load_fast():
    tmp = frames.ROOT/'generated/work_W713'
    path = tmp/'fast.dylib'
    if not path.exists():
        env = dict(os.environ,TMPDIR=str(tmp),CLANG_MODULE_CACHE_PATH=str(tmp/'clang'))
        subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',
                        'scripts/work/W713/partition_fast.cpp','-o',str(path)],check=True,env=env)
    lib = C.CDLL(str(path))
    lib.fast3.argtypes = LIB.partition_test.argtypes
    lib.fast3.restype = C.c_int
    return lib.fast3


def test(basis,q,m,L,deadline,reverse=False):
    if len(basis)>=64:
        return dict(status='width')
    order = range(m-1,-1,-1) if reverse else range(m)
    data = bytes(v[j*m+i] for i in order for j in range(L+1) for v in basis)
    out = (C.c_uint64*3)()
    start = process_time()
    check = fast3 if q==3 else LIB.partition_test
    z = check(q,m,L,len(basis),data,deadline-start,out)
    if q==3 and m<82:
        assert z==LIB.partition_test(q,m,L,len(basis),data,deadline-start,(C.c_uint64*3)())
    return dict(status=['no','open','cap'][z],calls=out[0],spaces=out[1],lines=out[2],
                cpu=round(process_time()-start,3))


def brute(basis,q,m,L):
    # A true spelling table needs equal counts at every tag inside each
    # history profile, after deleting the optional extra copy.
    for coeff in product(range(q),repeat=len(basis)):
        x = tuple(sum(a*b for a,b in zip(coeff,v))%q for v in zip(*basis))
        cnt = Counter(tuple(x[i::m]) for i in range(m))
        extra = 0
        for h in {k[1:] for k in cnt}:
            bins = [cnt[(t,)+h] for t in range(q)]
            if min(bins)==0:
                extra = 99
            extra += sum(bins)-min(bins)*q
        if extra==m%q:
            return True
    return False


def tiny(q,deadline):
    rng = Random(713)
    count = Counter()
    for i in range(140):
        m = 10 if q==2 else 7
        L,d = rng.randint(1,3),rng.randint(1,5)
        basis = [[rng.randrange(q) for _ in range(m*(L+1))] for j in range(d)]
        if i%3==0:
            hs = [tuple(rng.randrange(q) for _ in range(L)) for _ in range(m//q)]
            table = [(t,)+h for t in range(q) for h in hs]
            if m%q:
                table.append(rng.choice(table))
            rng.shuffle(table)
            basis[0] = [x for block in zip(*table) for x in block]
        ok = brute(basis,q,m,L)
        assert i%3!=0 or ok
        outcomes = [test(basis,q,m,L,deadline,rev)['status'] for rev in (False,True)]
        assert all(z in ('open','no') for z in outcomes)
        if ok:
            assert outcomes==['open','open']
        count['legal' if ok else 'illegal'] += 1
        count['two_rejections'] += int(outcomes==['no','no'])
    return count


def plants(q,deadline):
    rng = Random(713)
    books = controls.load()
    bases = frames.decks()
    count = Counter()
    for name,f,u in frames.MACHINES:
        for lang in (['EN'] if q==3 else ['EN','FI']):
            x,_,_ = controls.draw(books,rng,f,q,lang)
            n = max(map(len,x))
            h = [[rng.randrange(q) for _ in range(82//q)] for _ in range(8)]
            k = [rng.randrange(q) for _ in range(n)]
            o = [rng.randrange(q) for _ in x]
            s = 22 if f=='F2' else 24
            tags = [[rng.randrange(q) if t<s else
                     (k[t]+o[i]+sum(h[d][r[t-1-d]] for d in range(8)))%q
                     for t in range(len(r))] for i,r in enumerate(x)]
            table,y = controls.table_and_ranks(rng,x,tags,q)
            controls.roundtrip(bases[name],f,u,y,table,x)
            v = [(t-table[0][1])%q for _,t in table]
            for a in h:
                v.extend((a[table[0][0]]-a[c])%q for c,t in table)
            for rev in (False,True):
                assert test([v],q,82,8,deadline,rev)['status']=='open'
            count[lang] += 1
            count['characters'] += sum(map(len,x))
    return count


def main(q):
    global fast3
    if q==3:
        fast3 = load_fast()
    cpu,start = process_time(),perf_counter()
    deadline = cpu+900
    checks = dict(tiny=tiny(q,deadline),plants=plants(q,deadline))
    print(checks,flush=True)
    data = {}
    aliases = {}
    bases = frames.decks()
    msgs = frames.inputs()
    for machine in frames.MACHINES:
        if process_time()>deadline:
            break
        name,f,u = machine
        y,bad = frames.packet(bases[name],f,u,msgs)
        assert not bad
        s = 22 if f=='F2' else 24
        label = run.key(machine)
        if q==3:
            remap = {}
            pattern = tuple(tuple(remap.setdefault(v,len(remap)) for v in r[s-8:]) for r in y)
            if pattern in aliases:
                prev = aliases[pattern]
                data[label] = dict(alias=prev,dim=data[prev]['dim'],tests=data[prev]['tests'])
                print(label,'alias of',prev,flush=True)
                continue
            aliases[pattern] = label
        both = feature.kernel(y,8,s,q)
        result = []
        for i,basis in enumerate(both):
            if process_time()>deadline:
                break
            v = [[x for j in range(9) for x in (0,)+z[j*81:(j+1)*81]] for z in basis]
            r = test(v,q,82,8,deadline,bool(i))
            result.append(r)
            data[label] = dict(dim=len(basis),tests=result)
            print(label,i,len(basis),r,round(process_time()-cpu,2),flush=True)
            frames.save(f'partition{q}.json',dict(controls=checks,cells=data,cpu=round(process_time()-cpu,3),
                        seconds=round(perf_counter()-start,3)))


    frames.save(f'partition{q}.json',dict(controls=checks,cells=data,cpu=round(process_time()-cpu,3),
                seconds=round(perf_counter()-start,3)))


if __name__=='__main__':
    main(int(sys.argv[1]))
