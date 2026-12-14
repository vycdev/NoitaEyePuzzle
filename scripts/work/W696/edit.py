"""Orchestrate the source edit checks. Only counts are persisted."""
import argparse
from collections import Counter, defaultdict
from itertools import product
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile
import time

from checks import emit
import inputs as inp

TMP = inp.ROOT/'generated/work_W696'


def build(work, stem):
    src = Path(__file__).with_name(stem+'.cpp')
    dest = Path(work)/stem
    env = dict(os.environ, TMPDIR=str(work), CLANG_MODULE_CACHE_PATH=str(Path(work)/'modules'))
    subprocess.run(['clang++', '-std=c++17','-Wall','-Wextra','-O3',str(src),'-o',str(dest)],
                   env=env,check=True)
    return dest


def pack(values):
    return bytes(c+33 for c in values)


def ticket(b,names,d,safe,e,ct,expected=None):
    if expected is None:
        expected = [bytes([90])]*2
    return b' '.join([str(v).encode() for v in (e,safe,len(b.acts))]+
                     [pack(a) for a in (d,names,b.Q,*b.acts,ct[0],expected[0],ct[1],expected[1])])


def packet(m,n,length,text,items):
    return (f'{m} {n} {length} {len(items)}\n'.encode() + pack(text) + b'\n' +
            b'\n'.join(items)+b'\n')


def run(exe, raw, timeout=600):
    before = time.perf_counter()
    task = subprocess.run([exe],input=raw,stdout=subprocess.PIPE,timeout=timeout,check=True)
    rows = [list(map(int,x.split())) for x in task.stdout.splitlines()]
    assert all(len(row)==14 for row in rows)
    return rows, time.perf_counter()-before


def distance(w,text):
    # Minimum Levenshtein distance to any contiguous source substring.
    dp = [0]*(len(text)+1)
    for i,c in enumerate(w,1):
        nextrow = [i]
        for j,x in enumerate(text,1):
            nextrow.append(min(dp[j]+1,nextrow[-1]+1,dp[j-1]+(x!=c)))
        dp = nextrow
    return min(dp)


def signature(hits):
    total = 0
    for word,(cost,_) in hits.items():
        v = 1
        for c in word:
            v = v*131+c+1
        total += v*7+cost
    return total % (2**64)


def toy(exe,e):
    text = bytes([0,1,1,0,1,1,1])
    d,read,Q = bytes([2,0,3,1]),bytes([0,3]),bytes([3,1,0,2])
    b = inp.Bank(read,Q,[Q[i:]+Q[:i] for i in [0,1,3]])
    wires = [bytes(v) for v in product(range(4),repeat=4)]
    items = []
    answers = []
    for safe in [0,1]:
        supported = defaultdict(dict)
        for word in map(bytes,product(range(2),repeat=4)):
            cost = distance(word,text)
            if cost > e:
                continue
            for key in product(*(b.direct[safe][p] for p in read)):
                ct = emit(d,read,b,word,dict(zip(read,key)))
                entry = supported[ct].setdefault(word,(cost,set()))
                entry[1].add(key)
        for i,u in enumerate(wires):
            v = wires[(i*73+17)%len(wires)] if i%2 else u
            items.append(ticket(b,read,d,safe,e,[u,v]))
            A,B = supported[u],supported[v]
            costs = [cu+cv for cu,x in A.values() for cv,y in B.values() if x&y]
            answers.append([len(A),signature(A),len(B),signature(B),len(A)*len(B),
                            len(costs),min(costs,default=999),0])
    rows, elapsed = run(exe,packet(4,2,4+e,text,items))
    assert len(rows)==len(answers)
    for row,want in zip(rows,answers):
        assert row[3:5]+row[8:]==want
    return dict(packets=len(rows),sides=2*len(rows),pairs=sum(a[-3] for a in answers),seconds=elapsed)


def plants(exe,n,text,banks,e):
    rng = random.Random(696)
    items = []
    tests = Counter()
    for i,b in enumerate(b for b in banks.values() if b.n==n):
        safe = i%2
        names = inp.namings(b.n,b.read)[(i//2)%4]
        key = {p:rng.choice(b.direct[safe][p]) for p in names}
        # Use a short real source block to make even higher-radius validation finite.
        for mode in ('original','substitute','delete','insert','mix'):
            seq = []
            for side,L in enumerate((24,20)):
                k = e if mode!='original' else 0
                delta = {'delete':k, 'insert':-k}.get(mode,0)
                offset = 0 if side==0 else len(text)-L-delta
                word = bytearray(text[offset:offset+L+delta])
                for j in range(k):
                    op = (['insert','delete','substitute'][j%3] if mode=='mix' else mode)
                    if mode=='mix' and k%3==1 and j==k-1:
                        op='substitute'
                    z = (0 if side==0 else len(word)-(op!='insert')) if not j else rng.randrange(1,len(word)-1)
                    if op=='substitute':
                        word[z] = (word[z]+rng.randrange(1,n))%n
                    elif op=='insert':
                        word.insert(z,rng.randrange(n))
                    else:
                        del word[z]
                assert len(word)==L
                seq.append(bytes(word))
            ct = [emit(inp.D,names,b,x,key) for x in seq]
            items.append(ticket(b,names,inp.D,safe,e,ct,seq))
            tests[mode] += 1
        if i>=7:
            break
    rows, elapsed = run(exe,packet(83,n,24+e,text,items))
    assert len(items)==len(rows) and all(v[11]>0 and not v[13] for v in rows)
    return dict(pairs=len(rows),types=tests,seconds=elapsed)


def eyes(exe,n,text,banks,e):
    old = {(i,j):x[0] for i,j,x in json.loads((inp.OUT/'eye.json').read_text())['settings']}
    rows,_ = inp.selected(banks)
    wire,_ = inp.panels()
    ct = [wire[0][:24],wire[1][:20]]
    items = []
    ids = []
    for row in rows:
        b = banks[row['tag']]
        if b.n==n:
            for j,names in enumerate(inp.namings(n,b.read)):
                ids.append((row['idx'],j))
                for radius in (0,e):
                    items.append(ticket(b,names,inp.D,row['safe'],radius,ct))
    result, elapsed = run(exe,packet(83,n,24+e,text,items))
    assert len(result)==len(items)
    records = []
    for id,zero,test in zip(ids,result[::2],result[1::2]):
        assert [zero[3],zero[8]]==[s['passed'] for s in old[id]]
        records.append([*id,*test[:4],*test[5:9],*test[10:]])
    return dict(n=n,seconds=elapsed,settings=len(ids),peaks=[max(x[i] for x in records) for i in (2,6)],
                strings=[sum(x[i] for x in records) for i in (5,9)],
                visits=[sum(x[i]+x[i+4] for x in records) for i in (3,4)],
                caps=sum(x[-1] for x in records),pairs=sum(x[-3] for x in records),runs=records)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('radius',type=int)
    args = parser.parse_args()
    e = args.radius
    start = time.perf_counter()
    TMP.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=TMP) as work:
        exe = build(work,'edit')
        result = dict(radius=e,toys=[toy(exe,r) for r in range(e+1)],arms={})
        print(result['toys'],flush=True)
        tables,_ = inp.banks()
        for n in inp.BOOKS:
            text = inp.source(n)[0]
            tests = plants(exe,n,text[:12000],tables,e)
            print(n,tests,flush=True)
            out = eyes(exe,n,text,tables,e)
            print({k:v for k,v in out.items() if k!='runs'},flush=True)
            result['arms'][n] = dict(tests=tests,**out)
            result['total_s'] = time.perf_counter()-start
            inp.save(f'edit{e}.json',result)


if __name__ == '__main__':
    main()
