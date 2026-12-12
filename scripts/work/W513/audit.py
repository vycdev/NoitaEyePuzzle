"""Audit all readings via differences. Add a complete-pattern null."""
import hashlib
import json
import random
import sys
import time
from pathlib import Path
sys.path.append('scripts/work/W488')
from history import carrier, A

OUT = Path('results/work/W513')
KEY = 'TREBL'+''.join(x for x in A if x not in 'TREBL')
INDEX = [KEY.index(x) for x in A]
WORDS = [('EYE','KNOWER'),('KNOWER','EYE'),('A','TREBLEEYEKNOWER')]


def inverse(row, arm):
    u,v = WORDS[arm//2]
    text = []
    previous = p = 0
    for i,c in enumerate(row):
        z = INDEX[c]-A.index(v[i%len(v)])
        if arm%2 and i:
            z -= row[i-1]
        p = (p+z-previous-A.index(u[i%len(u)]))%83
        text.append(A[p])
        previous = z
    return ''.join(text)


def run(texts):
    best = (0,0,0)
    for i,s in enumerate(texts):
        n = 0
        for j,c in enumerate(s):
            n = n+1 if c.isalpha() or c==' ' else 0
            best = max(best,(n,-i,n-j-1))
    return best


def test(rows):
    for arm in range(6):
        texts = [inverse(row,arm) for row in rows]
        n,i,j = run(texts)
        yield dict(arm=arm,n=n,panel=-i,start=-j,text=texts)


def permute(rng, seq):
    result = list(seq)
    for i in reversed(range(1,len(seq))):
        j = rng.randrange(i+1)
        result[i],result[j] = result[j],result[i]
    return result


def control(rows,marker,mode,case):
    rng = random.Random(int(hashlib.sha256(f'W513|{mode}|{case}'.encode()).hexdigest(),16))
    if mode=='labels':
        pool = [i for i in range(83) if i!=marker]
        chart = permute(rng,pool)
        chart.insert(marker,marker)
        return [[chart[c] for c in row] for row in rows]
    packet = []
    for row in rows:
        while True:
            x = permute(rng,row)
            if not any(a==b for a,b in zip([marker]+x,x)):
                packet.append(x)
                break
    return packet


def main():
    start = time.perf_counter()
    raw,chart = carrier()
    rows = [[chart.index(v) for v in row[2:]] for row in raw]
    marker = chart.index(66)
    primary = json.loads((OUT/'screen.json').read_text())
    actual = list(test(rows))
    assert actual==primary['eyes']
    obs = max(r['n'] for r in actual)
    for mode in ('N','labels'):
        matrix = []
        best = None
        for case in range(1,200):
            packet = control(rows,marker,mode,case)
            results = list(test(packet))
            matrix.append([r['n'] for r in results])
            for r in results:
                if not best or r['n']>best['n']:
                    best = dict(case=case,**r)
        tail = sum(max(row)>=obs for row in matrix)
        if mode=='N':
            assert matrix==primary['null'] and best==primary['best'] and tail==primary['tail']
        else:
            from screen import evaluate
            assert evaluate(control(rows,marker,mode,best['case']))[best['arm']]=={
                k:v for k,v in best.items() if k!='case'}
            (OUT/'labels.json').write_text(json.dumps(dict(null=matrix,best=best,tail=tail),
                                                      ensure_ascii=False)+'\n')
            print(*best['text'],sep='\n')
        print(mode,tail,best['case'],best['arm'],best['n'],time.perf_counter()-start)


if __name__=='__main__':
    main()
