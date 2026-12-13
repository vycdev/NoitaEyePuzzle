"""Audit the two randomization distributions using direct paths of individual cards."""
import csv
from hashlib import sha256
import itertools
import json
from pathlib import Path
from random import Random
import time

OUT = Path('results/work/W579')
ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ " + ''.join(chr(i) for i in range(33,127)
                                                 if not 65<=i<=90)
ABC = ABC[:83]
WORDS = "PAHASILMÄ FUNGALALTAR RAINBOWMUSHROOM TRIPPING BOOK".split()


def read():
    bodies = {}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            if int(r['index']):
                bodies.setdefault(r['message'],[]).append(int(r['digits_base5'],5))
    chart = sorted({c for v in bodies.values() for c in v})
    return [[chart.index(x) for x in v] for v in bodies.values()]


def permute(packet,j):
    gen = Random(int.from_bytes(sha256(f'W579|E|{j}'.encode()).digest(),'big'))
    out = []
    for row in packet:
        while True:
            y = row.copy()
            for e in range(len(y)-1,1,-1):
                k = gen.getrandbits(e.bit_length())
                while k>=e:
                    k = gen.getrandbits(e.bit_length())
                y[e],y[1+k] = y[1+k],y[e]
            if not any(x==z for x,z in itertools.pairwise(y)):
                out.append(y)
                break
    return out


def evaluate(packet,key):
    moves = []
    for i,c in enumerate((''.join(key)*3)[:135]):
        last = moves[-1][1] if i else 0
        moves.append((i%83,(last+ABC.index(c)+1)%83))
    result = []
    for delay in [0,1]:
        texts = []
        best = 0
        for row in packet:
            run = 0
            text = ''
            for t,x in enumerate(row[1:]):
                path = moves[:t+1-delay]
                q = x
                for a,b in path:
                    q = b if q==a else a if q==b else q
                text += ABC[q]
                run = run+1 if ABC[q].isupper() or ABC[q]==' ' else 0
                best = max(best,run)
                for a,b in reversed(path):
                    q = b if q==a else a if q==b else q
                assert q==x
            texts.append(text)
        result.append((best,texts))
    return result


def main():
    start = time.monotonic()
    record = json.loads((OUT/'trial.json').read_text())
    e = record['eye']
    rows = read()
    assert ABC==record['alphabet'] and len(rows)==9 and len(''.join(WORDS))*3>=135
    seen = set()
    for i,w in enumerate(record['orders']):
        assert sorted(w.split())==sorted(WORDS)
        seen.add(w)
        a = evaluate(rows,w.split())
        assert [x for x,_ in a]==e['orders'][i]
        if i==0:
            assert w.split()==WORDS and [s for _,s in a]==e['texts'][:2]
        if i==e['order_control']//2:
            assert a[e['order_control']%2][1]==e['texts'][2]
    assert len(seen)==120
    for j in range(199):
        b = evaluate(permute(rows,j),WORDS)
        assert [x for x,_ in b]==e['N1'][j]
        if j==e['wire_control'][0]:
            assert b[e['wire_control'][1]][1]==e['texts'][3]
    for v in e['texts']:
        print('letters/space',sum(c.isupper() or c==' ' for c in ''.join(v)))
    print('seconds',time.monotonic()-start)


if __name__=='__main__':
    main()
