"""Run from repository root with python3 -B scripts/work/W503/maze.py."""
import hashlib
import json
import random
import sys
import time
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, 'scripts/work/W494')
from trial import ABC, LETTER, SIZES, inputs, verse

OUT = Path('results/work/W503')
MENU = [r+s for r in ('DLLU','ULLD','rows') for s in '+-']
KEY = [ABC.index(c) for c in 'MWYA']


@lru_cache(None)
def path(n, route):
    out = []
    for col in sorted(range(4), key='MWYA'.__getitem__):
        track = range(col, n, 4)
        used = set()
        row = 0
        for t in range(len(track)):
            if t:
                d = 1 if route == 'rows' else {'D':1,'L':-2,'U':-1}[route[(t-1)%4]]
                row = (row+d) % len(track)
                while row in used:
                    row = (row+1) % len(track)
            used.add(row)
            out.append(track[row])
    assert sorted(out)==list(range(n))
    return out


def encode(p, arm):
    sign = 1 if arm[-1]=='+' else -1
    return [(p[j]+sign*KEY[i%4])%83 for i,j in enumerate(path(len(p),arm[:-1]))]


def decode(c, arm):
    sign = 1 if arm[-1]=='+' else -1
    pairs = [(dst,(x-sign*KEY[i%4])%83)
             for i,(dst,x) in enumerate(zip(path(len(c),arm[:-1]),c))]
    return [v for _,v in sorted(pairs)]


@lru_cache(None)
def addresses(n, arm):
    # Independent row-major address book: choose free successor by cyclic distance.
    step = {'DLLU':(1,-2,-2,-1),'ULLD':(-1,-2,-2,1),'rows':(1,)}[arm[:-1]]
    addr = [None]*n
    k = 0
    for col in (3,0,1,2):
        height = n//4 + int(col<n%4)
        free = list(range(height))
        target = 0
        for t in range(height):
            r = min(free,key=lambda j:(j-target)%height)
            free.remove(r)
            offset = (12,22,24,0)[k&3]
            addr[4*r+col] = (k,offset if arm.endswith('+') else -offset)
            k += 1
            target = r+step[t%len(step)]
    assert sorted(i for i,_ in addr)==list(range(n))
    return addr


def replay(p, arm):
    c = [None]*len(p)
    for x,(k,b) in zip(p,addresses(len(p),arm)):
        c[k] = (x+b)%83
    return c


def check(c, arm):
    p = decode(c, arm)
    assert p==[(c[i]-b)%83 for i,b in addresses(len(c),arm)]
    assert replay(p,arm)==encode(p,arm)==c
    return p


def controls():
    assert KEY==[12,22,24,0]
    assert all(bool(LETTER.fullmatch(c))==(c.isalpha() or c==' ') for c in ABC)
    plants = [[ABC.index(a) for a in s] for s in verse()]
    assert list(map(len,plants))==SIZES*2
    for arm in MENU:
        for p in plants:
            assert check(replay(p,arm),arm)==p
        for n in list(range(1,41))+SIZES:
            for a in range(83):
                p = [(a+j)%83 for j in range(n)]
                assert check(encode(p,arm),arm)==p
            c = replay(p,arm)
            for j,(k,b) in enumerate(addresses(n,arm)):
                broken = c.copy()
                broken[k] = (broken[k]+1)%83
                alt = p.copy()
                alt[j] = (alt[j]+1)%83
                assert check(broken,arm)==alt and replay(p,arm)!=broken


def shuffle(packet, case, fixed=1, tag='N'):
    seed = hashlib.sha256(f'W503|{tag}|{case}'.encode()).digest()
    rng = random.Random(int.from_bytes(seed,'big'))
    out = []
    for panel in packet:
        prefix = panel[:fixed+1]
        while True:
            tail = panel[fixed+1:]
            rng.shuffle(tail)
            s = prefix+tail
            if all(a!=b for a,b in zip(s[1:],s[2:])):
                break
        assert sorted(s)==sorted(panel)
        out.append(s)
    return out


def score(packet):
    records = {}
    for arm in MENU:
        text = []
        best = (0,None,None)
        for i,s in enumerate(packet):
            p = check(s[2:],arm)
            assert [s[0],66]+replay(p,arm)==s
            line = ''.join(ABC[x] for x in p)
            text.append(line)
            for m in LETTER.finditer(line):
                if len(m[0])>best[0]:
                    best = (len(m[0]),i,m.start())
        records[arm] = dict(best=best,text=text)
    return records


def winner(records):
    a = max(records,key=lambda k:records[k]['best'][0])
    return [a,*records[a]['best']]


def main():
    start = time.perf_counter()
    controls()
    packet = inputs()
    actual = score(packet)
    null = []
    strongest = None
    for case in range(1,100):
        records = score(shuffle(packet,case))
        w = winner(records)
        if strongest is None or w[1]>strongest['best'][0]:
            strongest = dict(case=case,arm=w[0],**records[w[0]])
        null.append(w)
    w = winner(actual)
    p = (1+sum(r[1]>=w[1] for r in null))/100
    result = dict(actual=actual,winner=w,p=p,null=null,strongest=strongest,
                  seconds=time.perf_counter()-start)
    (OUT/'trial.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    print(w,p,result['seconds'])
    for a,r in list(actual.items())+[('null '+str(strongest['case'])+strongest['arm'],strongest)]:
        print(a,r['best'])
        print(*r['text'],sep='\n')


if __name__=='__main__':
    main()
