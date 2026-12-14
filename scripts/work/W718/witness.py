"""Small standalone W718 witness. Standard library only, no research imports."""
import csv
import json
from pathlib import Path

P = 2147483647
A = 16807
S = 234899046


def table(x, n, constant):
    start = x
    draws = 0
    for j in range(n-1,-1,-1):  # j=0 on the last row
        h = 82 if constant else 11*(j+1)%83
        missing = set(range(83))-{h}
        row = []
        for _ in range(4096):
            draws += 1
            x = A*x%P
            label = (576*x)//(7*P) if constant else (902*x+3*P)//(11*P)
            if label in missing:
                row.append(label)
                missing.remove(label)
                if len(missing)==1:
                    break
        assert len(row)==81
        row.append(missing.pop())
        assert len(set(row))==82 and h not in row
    assert x==S
    deck = list(range(83))
    for i in range(82,73,-1):
        x = A*x%P
        k = (i*x+P//2)//P
        deck[i],deck[k] = deck[k],deck[i]
    assert x==1465118639
    return start,draws,deck[74:]


def run():
    names = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    msgs = json.loads(Path('data/derived/messages.json').read_text())['messages']
    tail = [msgs[name]['values'][0] for name in names]
    with open('data/derived/trigrams.csv') as f:
        first = {r['message']:int(r['digits_base5'],5) for r in csv.DictReader(f) if r['index']=='0'}
    assert tail==[first[name] for name in names]
    for constant,starts in [(True, [1080008960,87665980,2009127233,2044484946]),
                            (False,[419559373,76253641,1265185227,1862966817])]:
        for n,seed in zip((27,30,74,82),starts):
            start,draws,cards = table(seed,n,constant)
            assert cards==tail
            print('constant' if constant else 'distinct',n,start,draws,cards)


if __name__ == '__main__':
    run()
