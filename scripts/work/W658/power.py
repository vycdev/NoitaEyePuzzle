"""Supplied-key power and exact no-double census. No Eye input."""
import bisect
import hashlib
from itertools import accumulate
import json
import math
import subprocess
import time
from trial import (ALPHABET,LENGTHS,MENU,OUT,books,stream,rng,replay,transform,
                   legal,RUN,rectangle)

BIN = 'generated/work_W658/power'
LENS = [n-1 for n in LENGTHS]
GOOD = [i for i,c in enumerate(ALPHABET) if c==' ' or c.isalpha()]
OTHER = [x for x in range(83) if x not in GOOD]
assert len(GOOD)==45


def census(book):
    # Bit j = possible start j. Disallow the one rank causing a double.
    jobs = [' '.join(map(str,LENS))]
    counts = {key:[0]*9 for key in MENU}
    totals = [sum(len(r)-n+1 for r in book) for n in LENS]
    for r in book:
        jobs.append(' '.join(map(str,[len(r),*r])))
        masks=[bytearray((len(r)+7)//8) for i in range(30)]
        for j,x in enumerate(r):
            masks[x][j//8] |= 1<<(j%8)
        bad=[int.from_bytes(b,'little') for b in masks]+[0]*53
        for key in MENU:
            alive=(1<<len(r))-1
            for t,k in enumerate(rectangle(key)[:max(LENS)]):
                alive &= ~(bad[-k]>>t)
                if t+1 in LENS:
                    counts[key][LENS.index(t+1)]+=bin(alive&((1<<(len(r)-t))-1)).count('1')
    resp=subprocess.run([BIN,'count'],input='\n'.join(jobs)+'\n',text=True,
                        stdout=subprocess.PIPE,check=True)
    table=[list(map(int,l.split())) for l in resp.stdout.splitlines()]
    assert len(table)==50
    assert list(map(sum,zip(*table)))==[v for k in MENU for v in counts[k]]
    probs={k: math.prod(a/b for a,b in zip(counts[k],totals)) for k in MENU}
    print('independent nine',min(probs.values()),max(probs.values()),flush=True)
    return dict(counts=counts,totals=totals,probabilities=probs)


def make(book,key,label,i):
    g=rng(label,i)
    k=stream(key)
    cumulative=[list(accumulate(len(r)-n+1 for r in book)) for n in LENS]
    for attempt in range(1,10001):
        sources=[[],[],[]]
        for n,ends in zip(LENS,cumulative):
            while True:
                start=g.randrange(ends[-1])
                j=bisect.bisect_right(ends,start)
                pos=start-(ends[j-1] if j else 0)
                row=book[j][pos:pos+n]
                if all((x+y)%83 for x,y in zip(row,k)):
                    break
            idx=g.sample(range(n),n//4)
            sources[0].append(row[:])
            for z,t in enumerate(idx,1):
                row[t]=g.choice([x for x in OTHER if (x+k[t])%83])
                if z==n//10:
                    sources[1].append(row[:])
            sources[2].append(row)
        wires=[ [transform(r,k) for r in packet] for packet in sources]
        if all(len({66}|{x for r in rows for x in r})==83 for rows in wires):
            for rows,plain in zip(wires,sources):
                assert replay(rows,key)[0]==plain
                assert all(legal(row,66) for row in rows)
            return wires,attempt
    raise RuntimeError('packet cap')


def peaks(rows):
    # Recount by regular expression and independent table inverse.
    top=[]
    for key in MENU:
        plain,_=replay(rows,key)
        top.append(max(len(m[0]) for row in plain
                       for m in RUN.finditer(''.join(ALPHABET[x] for x in row))))
    return [max(top[:8]),max(top[8:])]


def study(book,lang,key):
    label=f'power-{lang}-{key}'
    jobs=[' '.join(map(str,GOOD))]
    checks=[]
    tries=[]
    for i in range(1,25):
        wires,attempt=make(book,key,label,i)
        tries.append(attempt)
        for level,rows in enumerate(wires):
            seed=int.from_bytes(hashlib.sha256(
                f'W658|{label}|{i}'.encode()).digest()[:8],'big')
            jobs.append(str(seed))
            jobs.extend(' '.join(map(str,[len(r),*r])) for r in rows)
            checks.append(peaks(rows))
    proc=subprocess.run([BIN],input='\n'.join(jobs)+'\n',text=True,
                        stdout=subprocess.PIPE,check=True)
    raw=[list(map(int,line.split())) for line in proc.stdout.splitlines()]
    assert [r[:2] for r in raw]==checks and len(raw)==72
    results={}
    for j in range(3):
        wins=joint=ties=stat=0
        for f,r,n,s,topN,topV in raw[j::3]:
            if j==0:
                assert f==135
            passed=min(n,s)<5 and max(n,s)<10
            win=f>max(r,topV)
            wins+=win
            stat+=passed
            ties+=f==max(r,topV)
            joint+=passed and win
        results[[0,10,25][j]]=[wins,stat,joint,ties]
    print(lang,key,results,flush=True)
    return dict(results=results,tries=tries,raw=raw)


def main():
    start=time.monotonic()
    report={}
    for lang,book in books():
        report[lang]=dict(census=census(book),power={key:study(book,lang,key) for key in MENU[:8]})
    elapsed=time.monotonic()-start
    print(elapsed)
    (OUT/'power.json').write_text(json.dumps(dict(seconds=elapsed,report=report))+'\n')


if __name__=='__main__':
    main()
