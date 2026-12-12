"""Recount via a matrix transpose, translated byte strings and delimiter splitting."""
import hashlib
import json
import random
import time
from functools import lru_cache

from grille import MENU, OUT, display, encode, legal, matrix, packet, shuffle


@lru_cache(None)
def indices(s,n):
    return [i+col.index(1) for i in range(0,n,36)
            for col in zip(*matrix(s,i//36,min(36,n-i)))]


def read(w,s):
    key = [10,0,11,4,21,0,11,0]
    return bytes((w[j]+83-key[j%8])%83 for j in indices(s,len(w)))


TRANS = b'+'*30 + b'-'*226


def evaluate(rows):
    return [[len(max(read(w,s).translate(TRANS).split(b'-'),key=len))
             for w in rows] for s in MENU]


def run():
    start = time.perf_counter()
    full,chart,rows = packet()
    head = chart.index(66)
    trial = json.loads((OUT/'trial.json').read_text())
    assert evaluate(rows)==list(trial['eye'].values())
    for case,expected in enumerate(trial['null'],1):
        assert max(map(max,evaluate(shuffle(rows,head,case))))==expected
    top = -1
    maxima = []
    for case in range(1,1000):
        rng = random.Random(int(hashlib.sha256(f'W542|labels|{case}'.encode()).hexdigest(),16))
        table = list(range(83))
        table.remove(head)
        rng.shuffle(table)
        table.insert(head,head)
        assert sorted(table)==list(range(83)) and table[head]==head
        wires = [[table[v] for v in row] for row in rows]
        assert all(legal(w,head) for w in wires)
        scores = list(map(max,evaluate(wires)))
        maxima.append(max(scores))
        if maxima[-1]>top:
            top = maxima[-1]
            best = (case,MENU[scores.index(top)],wires)
    case,s,wires = best
    plain = [read(w,s) for w in wires]
    for v,w,raw in zip(plain,wires,full):
        assert raw[:2]+[chart[x] for x in encode(v,s)]==[raw[0],66]+[chart[x] for x in w]
    display(s,plain)
    eye = max(map(max,evaluate(rows)))
    summary = dict(p=(1+sum(v>=eye for v in maxima))/1000,peak=top,case=case,
                   setting=s,seconds=time.perf_counter()-start)
    print(summary)
    (OUT/'labels.json').write_text(json.dumps(dict(summary,maxima=maxima))+'\n')


if __name__=='__main__':
    run()
