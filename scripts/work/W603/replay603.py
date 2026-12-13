"""Reproduce the primary readings from CSV using position counts, plus Phase."""
import csv
import hashlib
import json
import random
import time
from collections import Counter
from functools import lru_cache

from deal import ROOT, OUT, BULK, ALPHABET, draw, evaluate, pin


def from_csv():
    wires = {}
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for record in csv.DictReader(f):
            if int(record['index']):
                wires.setdefault(record['message'],[]).append(int(record['digits_base5'],5))
    assert list(wires)==[x+str(i) for i in range(1,6) for x in ('east','west')][:9]
    labels = set().union(*map(set,wires.values()))
    chart = {v:sum(w<v for w in labels) for v in labels}
    assert all(chart[r[0]]==66 for r in wires.values())
    return [[chart[v] for v in r[1:]] for r in wires.values()]


@lru_cache(None)
def addresses(n,depth,back):
    # At digit j count preceding branches among indices sharing the lower j digits.
    where = []
    for i in range(n):
        pos = 0
        for stride in (1,5,25)[:depth]:
            for digit in (0,3,1,4,2):
                if digit == i//stride%5:
                    break
                pos += len(range(i%stride+digit*stride,n,stride*5))
        where.append(pos+i//(5**depth))
    assert set(where)==set(range(n))
    if back:
        return where
    result = [None]*n
    for i,j in enumerate(where):
        result[j] = i
    return result


def read(packet):
    scores = []
    outputs = []
    for k in range(12):
        lengths,lines = [],[]
        for row in packet:
            dest = addresses(len(row),1+k//4,k%4>=2)
            line = ['']*len(row)
            for t,x in enumerate(row):
                offset = (7,35,16,27,6)[t%5]
                line[dest[t]]=ALPHABET[(x+(-1 if k%2==0 else 1)*offset)%83]
            cuts = [-1]+[i for i,c in enumerate(line) if c not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ']+[len(line)]
            lengths.append(max(b-a-1 for a,b in zip(cuts,cuts[1:])))
            lines.append(''.join(line))
        scores.append(lengths)
        outputs.append(tuple(lines))
    return scores,outputs


def sample(original,arm,rep,stride):
    rng = random.Random(int(hashlib.sha256(('W603|%s|%d'%(arm,rep)).encode()).hexdigest(),16))
    result = []
    for row in original:
        while True:
            x = row[:]
            for j in range(stride):
                for i in reversed(range(j+stride,len(x),stride)):
                    other = j+stride*rng.randrange((i-j)//stride+1)
                    x[i],x[other] = x[other],x[i]
            if x[0]!=66 and all(a!=b for a,b in zip(x,x[1:])):
                break
        for j in range(stride):
            assert sorted(x[j::stride])==sorted(row[j::stride])
        result.append(x)
    return result


def main():
    start = time.monotonic()
    report = json.loads((OUT/'primary.json').read_text())
    rows = from_csv()
    scores,outputs = read(rows)
    assert (scores,outputs)==evaluate(rows)
    assert scores==report['scores']
    summary = {}
    for stride,arm in [(1,'N'),(5,'Phase')]:
        maxima = []
        best = (-1,)
        for rep in range(199):
            x = sample(rows,arm,rep,stride)
            other,attempts = draw(rows,rep,arm,stride)
            assert x==other
            if stride==1:
                assert attempts==report['attempts'][rep]
            values,texts = read(x)
            assert (values,texts)==evaluate(x)
            maxima.append(max(map(max,values)))
            for k,v in enumerate(values):
                if (max(v),-k,-rep)>best:
                    best = max(v),-k,-rep
                    winner = texts[k]
        summary[arm] = dict(hist=dict(Counter(maxima)),best=[best[0],-best[1],-best[2]],
                            tail=(1+sum(v>=report['score'] for v in maxima))/200)
        if stride==1:
            assert maxima==report['maxima']
            saved = (BULK/'read.txt').read_text().splitlines()
            assert [r.split('|',1)[1][:-1] for r in saved if ' |' in r]==[
                r for packet in outputs+[winner] for r in packet]
        else:
            path = BULK/'phase.txt'
            path.write_text('\n'.join(winner)+'\n')
            summary['Phase']['phase.txt']=pin(path)
            summary['maxima']=maxima
    summary['seconds'] = time.monotonic()-start
    print({k:v for k,v in summary.items() if k!='maxima'})
    (OUT/'replay.json').write_text(json.dumps(summary,indent=1)+'\n')


if __name__=='__main__':
    main()
