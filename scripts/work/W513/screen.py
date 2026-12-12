"""From repository root, python3 -B scripts/work/W513/screen.py."""
import hashlib
import json
import random
import sys
import time
import unicodedata
from pathlib import Path

sys.path.insert(0, 'scripts/work/W478')
from trial import data, score
sys.path.insert(0, 'scripts/work/W060')
from solver import ALPHABET as A, LENGTHS

OUT = Path('results/work/W513')
B = ''.join(dict.fromkeys('TREBLE'+A))
INVERSE = [B.index(c) for c in A]
ARMS = [(step, word, f) for step, word in
        [('EYE','KNOWER'), ('KNOWER','EYE'), ('A','TREBLEEYEKNOWER')] for f in (0,1)]


def books():
    for name, first in [('english_pg5186',1242), ('finnish_pg7000',98)]:
        lines = Path(f'data/reference_texts/kalevala_{name}.txt').read_text().splitlines()
        text = unicodedata.normalize('NFC',''.join(lines[first-1:first+99])).upper()
        text = ''.join(c for c in text if c.isalpha())[:1018]
        assert len(text)==1018 and set(text)<=set(A[:29])
        yield text


def decode(row, arm):
    step, word, f = ARMS[arm]
    s = prev = 0
    text = []
    for t, c in enumerate(row):
        s = (s + A.index(step[t%len(step)])) % 83
        text.append(A[(INVERSE[c]-s-A.index(word[t%len(word)])-f*prev)%83])
        prev = c
    return ''.join(text)


def forward(text, arm):
    # Independent cycle totals, explicit keyed prefix and emitted-rank lookup.
    key = [19,17,4,1,11]
    key.extend(x for x in range(83) if x not in key)
    steps, adds = [([4,24,4],[10,13,14,22,4,17]),
                   ([10,13,14,22,4,17],[4,24,4]),
                   ([0],[19,17,4,1,11,4,4,24,4,10,13,14,22,4,17])][arm//2]
    wire = []
    for t, ch in enumerate(text):
        q, r = divmod(t+1,len(steps))
        j = A.index(ch)+q*sum(steps)+sum(steps[:r])+adds[t%len(adds)]
        if arm%2 and t:
            j += wire[-1]
        wire.append(key[j%83])
    return wire


def controls():
    for arm in range(6):
        for book in books():
            start = 0
            for n in LENGTHS:
                p = book[start:start+n-1]
                assert decode(forward(p,arm),arm)==p
                start += n-1
            assert start==len(book)
        for k in range(83):
            wire = [(k+i)%83 for i in range(135)]
            p = ''.join(A[i] for i in wire)
            assert decode(forward(p,arm),arm)==p
            assert forward(decode(wire,arm),arm)==wire


def shuffled(packet, marker, case):
    rng = random.Random(int.from_bytes(hashlib.sha256(f'W513|N|{case}'.encode()).digest(),'big'))
    for c in packet:
        while True:
            row = c.copy()
            rng.shuffle(row)
            if row[0]!=marker and all(x!=y for x,y in zip(row,row[1:])):
                assert sorted(row)==sorted(c)
                yield row
                break


def evaluate(packet, actual=None):
    results = []
    for arm in range(6):
        texts = []
        for i,row in enumerate(packet):
            text = decode(row,arm)
            texts.append(text)
            wire = forward(text,arm)
            assert wire==row
            if actual:
                raw, chart = actual
                assert [raw[i][0],66]+[chart[j] for j in wire]==raw[i]
                for j,v in enumerate(row):
                    x = row.copy()
                    x[j] = next((v+d)%83 for d in range(1,83)
                                if (v+d)%83 not in ([row[j-1] if j else chart.index(66)]+row[j+1:j+2]))
                    diff = {t:(A.index(b)-A.index(a))%83 for t,(a,b) in
                            enumerate(zip(text,decode(x,arm))) if a!=b}
                    expected = {j:(INVERSE[x[j]]-INVERSE[v])%83}
                    if arm%2 and j+1<len(row):
                        expected[j+1] = (v-x[j])%83
                    assert diff==expected
        n,i,j = score(texts)
        results.append(dict(arm=arm,n=n,panel=-i,start=-j,text=texts))
    return results


def main():
    start = time.perf_counter()
    controls()
    raw, chart, packet = data()
    assert tuple(len(r)-1 for r in raw)==LENGTHS
    eyes = evaluate(packet,(raw,chart))
    obs = max(r['n'] for r in eyes)
    null = []
    best = None
    for case in range(1,200):
        rows = list(shuffled(packet,chart.index(66),case))
        results = evaluate(rows)
        null.append([r['n'] for r in results])
        win = max(results,key=lambda r:r['n'])
        if best is None or win['n']>best['n']:
            best = dict(case=case,**win)
    tail = sum(max(row)>=obs for row in null)
    print([x['n'] for x in eyes],tail,best['case'],best['n'],time.perf_counter()-start)
    (OUT/'screen.json').write_text(json.dumps(dict(eyes=eyes,null=null,best=best,tail=tail),
                                               ensure_ascii=False)+'\n')


if __name__=='__main__':
    main()
