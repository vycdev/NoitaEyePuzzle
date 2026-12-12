"""Nonconstructive support certificates for Follow-up 3."""
import hashlib
import itertools
import json
import random
import subprocess
import time
from trial import OUT, MENU, M, data
from verify import convert


def inputs():
    raw,chart,pkt=data()
    for tag,words,mode in MENU:
        sets=[]
        for lane,word in enumerate(words):
            p=len(word)
            for phase in range(p):
                sets.append({sum(x*y for x,y in zip(M[3,mode][1][lane],r[j:j+3]))%83
                             for r in pkt for j in range(phase*3,len(r)-2,3*p)})
        yield tag,sets


def independent():
    from replay import read_trigram_digits
    from verify import NAMES, KEY, ARMS, A
    from pathlib import Path
    raw=read_trigram_digits(Path('data/derived/trigrams.csv'))
    chart=sorted({x for name in NAMES for x in raw[name][1:]})
    for tag in ARMS:
        bins={(i,j):set() for i,c in enumerate(tag[:3]) for j in range(len(KEY[c]))}
        for name in NAMES:
            row=[chart.index(x) for x in raw[name][2:]]
            cut=len(row)-len(row)%3
            # Closed forms on unsheared triples, cancel the literal key.
            for j,c in enumerate(convert(row[:cut],tag,False)):
                word=KEY[tag[j%3]]
                phase=(j//3)%len(word)
                bins[j%3,phase].add((A.index(c)+A.index(word[phase]))%83)
        yield tag,list(bins.values())


def line(n,sets):
    return f'{n} {len(sets)}\n'+''.join(
        ''.join('1' if x in b else '0' for x in range(n))+'\n' for b in sets)


def run(alt,stream):
    out=subprocess.check_output(['generated/work_W478/holes']+(['alt'] if alt else []),
                                input=stream,text=True)
    for row in out.splitlines():
        terms=row.split()
        yield list(map(int,terms[:-1])),float(terms[-1])


def finite():
    cases=[]
    expect=[]
    for n in (5,7,11):
        for i in range(40):
            rng=random.Random(int(hashlib.sha256(f'W478|tiny{n}|{i}'.encode()).hexdigest(),16))
            sets=[set(rng.sample(range(n),rng.randrange(1,n+1))) for _ in range(3)]
            cases.append(line(n,sets))
            moves=[[{(x+d)%n for x in s} for d in range(n)] for s in sets]
            minimum=min(len(sets[0]|a|b) for a,b in itertools.product(*moves[1:]))
            counts=[]
            for k in range(1,n-minimum+2):
                count=0
                for omitted in itertools.combinations(range(n),k):
                    if all(any(s.isdisjoint(omitted) for s in choices) for choices in moves):
                        count+=1
                assert count%n==0
                counts.append(count//n)
            assert counts[-1]==0 and all(counts[:-1])
            expect.append(counts)
    for alt in (0,1):
        assert [x for x,t in run(alt,''.join(cases))]==expect


def main():
    start=time.perf_counter()
    finite()
    p=list(inputs())
    q=list(independent())
    assert p==q and len(p)==18
    cases={}
    for (tag,s),(_,v) in zip(p,q):
        a,ts=next(run(False,line(83,s)))
        b,tt=next(run(True,line(83,v)))
        if min(a+b)>=0:
            assert a==b
            floor=84-len(a)
        else:
            floor=None
        cases[tag]=dict(shapes=a,check=b,minimum=floor,seconds=[ts,tt])
        print(tag,a,ts,tt,flush=True)
        (OUT/'holes.json').write_text(json.dumps(dict(cases=cases,seconds=time.perf_counter()-start),indent=1)+'\n')


if __name__=='__main__':
    main()
