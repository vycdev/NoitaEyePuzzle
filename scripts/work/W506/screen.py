"""Run from repository root with python3 -B."""
import hashlib
import itertools
import json
import random
import sys
import time
from collections import deque
from pathlib import Path

sys.path.insert(0, 'scripts/work/W494')
from trial import ABC, LETTER, inputs, verse, clean

OUT = Path('results/work/W506')
BULK = Path('generated/work_W506')
COUNTS = (34, 12, 14, 8)
ORDERS = list(dict.fromkeys([COUNTS, COUNTS[::-1], *itertools.permutations(COUNTS)]))
RING = ('UUSIASALAISUUKSIA'*5)[:83]
assert len(RING)==83 and len(ABC)==83


def key(order):
    live = list(range(83))
    j = 0
    picks = []
    for t in range(83):
        j = (j + order[t%4] - 1) % len(live)
        picks.append(live.pop(j))
    return picks, ''.join(RING[i] for i in picks)


def replay(order, picks):
    q = deque(enumerate(itertools.islice(itertools.cycle('UUSIASALAISUUKSIA'),83)))
    survivors = list(range(83))
    first = 0
    ranks = []
    for n, wanted in zip(itertools.cycle(order),picks):
        q.rotate(1-n)
        idx, char = q.popleft()
        assert idx == wanted
        pos = survivors.index(idx)
        assert (pos-first)%len(survivors) == (n-1)%len(survivors)
        survivors.remove(idx)
        first = pos
        ranks.append(ABC.index(char))
    assert not q and not survivors
    return ranks


def encode(txt, ranks, sign):
    return [(ABC.index(c)+sign*k)%83 for c,k in zip(txt,itertools.cycle(ranks))]


def decode(row, phrase, sign):
    return ''.join(ABC[(x-sign*ABC.index(phrase[t%83]))%83] for t,x in enumerate(row))


def controls():
    plants = list(verse())
    arms = []
    for order in ORDERS:
        picks, phrase = key(order)
        ranks = replay(order,picks)
        for sign in [1,-1]:
            for txt in plants+[c*83 for c in ABC]:
                cipher = encode(txt,ranks,sign)
                assert decode(cipher,phrase,sign)==txt
                if len(txt)!=83:
                    for i,x in enumerate(cipher):
                        changed = cipher.copy()
                        changed[i]=(x+1)%83
                        other=decode(changed,phrase,sign)
                        assert other == txt[:i]+ABC[(ABC.index(txt[i])+1)%83]+txt[i+1:]
                        assert encode(other,ranks,sign)==changed and changed!=cipher
            arms.append(dict(order=order,sign=sign,picks=picks,key=phrase,ranks=ranks))
    assert len(set(a['key'] for a in arms))==24
    return arms


def rng(tag,case):
    return random.Random(int.from_bytes(hashlib.sha256(f'W506|{tag}|{case}'.encode()).digest(),'big'))


def shuffle(packet, case):
    prng = rng('N',case)
    out = []
    for row in packet:
        while True:
            new = row[2:]
            prng.shuffle(new)
            if clean(new):
                break
        assert sorted(new)==sorted(row[2:])
        out.append(row[:2]+new)
    return out


def evaluate(packet, arms):
    texts, scores = [], []
    for a in arms:
        panels = [decode(s[2:],a['key'],a['sign']) for s in packet]
        for s,txt in zip(packet,panels):
            assert [s[0],66]+encode(txt,a['ranks'],a['sign'])==s
        runs = [(len(m[0]),i,m.start()) for i,p in enumerate(panels) for m in LETTER.finditer(p)]
        scores.append(max(runs,key=lambda r:r[0],default=(0,0,0)))
        texts.append(panels)
    return scores,texts


def main():
    start=time.perf_counter()
    arms=controls()
    packet=inputs()
    actual, texts=evaluate(packet,arms)
    assert len(set(map(tuple,texts)))==48
    best=max(s[0] for s in actual)
    null=[]
    record=-1
    for case in range(99):
        scores, readings=evaluate(shuffle(packet,case),arms)
        vals=[s[0] for s in scores]
        null.append(vals)
        if max(vals)>record:
            record=max(vals)
            arm=vals.index(record)
            winner=dict(case=case,arm=arm,run=scores[arm])
            strongest=readings[arm]
    p=(1+sum(max(row)>=best for row in null))/100
    review=''.join(f'{i}\n'+'\n'.join(group)+'\n' for i,group in enumerate(texts+[strongest]))
    (BULK/'read.txt').write_text(review)
    result=dict(arms=arms,actual=actual,null=null,winner=winner,p=p,
                review_sha256=hashlib.sha256(review.encode()).hexdigest(),
                bytes=len(review.encode()),seconds=time.perf_counter()-start)
    (OUT/'screen.json').write_text(json.dumps(result)+'\n')
    print(actual,winner,p,result['seconds'])


if __name__=='__main__':
    main()
