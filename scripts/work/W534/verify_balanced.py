"""Recompute the balanced control using independent raw-unit likelihood and seat assignment."""
import hashlib
import json
import time
from collections import Counter
from statistics import fmean
from packets import OUT, LANG, ARMS, save, load, L
from rebuild import draw, allocate, plan, read_book
from check import verifier


def seats(w,shared,alphabet):
    left = sum(plan(w,shared,False).values())
    b = {c:1+int(c+c in w) for c in set(w)}
    while sum(b.values())<left:
        letter = min((c for c in b if b[c]<5),
                     key=lambda c:(3*sum(shared.values())*b[c]-len(w)*shared[c],c))
        b[letter] += 1
    return b


def feature(wires):
    rows = []
    for wire in wires:
        counts = Counter(min(5,k) for k in Counter(wire).values())
        rows.append([counts[j]/len(wire) for j in range(1,6)])
    return list(map(fmean,zip(*rows)))


def main():
    start = time.perf_counter()
    results = {}
    for lang in LANG:
        texts,freq = read_book(lang)
        alphabet = sorted(set(''.join(texts)) | set(freq))
        score = verifier([list(map(feature,load(f'{lang}-train-{a}'))) for a in ARMS])
        cut = sorted((score(feature(w)) for w in load(lang+'-independent-cal-packet','independent')),
                     reverse=True)[102]
        out = results[lang] = dict(cut=cut)
        for arm in ('scaled','packet','matched','apportioned'):
            rule = {'apportioned':seats,'matched':lambda w,p,abc:allocate(w,'ranked',p,abc,None)}.get(arm)
            digest = hashlib.sha256()
            n = 0
            per = []
            for verse in texts[14:]:
                accepted,calls,before = 0,0,n
                while accepted<100:
                    assert n<10000
                    blob = draw(lang+'-balanced-'+arm,n,[verse],freq,alphabet,rule)
                    digest.update(blob)
                    n += 1
                    if all(i in blob for i in range(83)):
                        accepted += 1
                        wires = [blob[sum(L[:j]):sum(L[:j+1])] for j in range(9)]
                        calls += score(feature(wires))>cut
                per.append([n-before,calls])
            out[arm] = dict(all_sha256=digest.hexdigest(),by_runo=per)
            print(lang,arm,n,flush=True)
    save('validation',dict(results=results,seconds=time.perf_counter()-start))


def compare():
    a,b = [json.loads((OUT/(k+'.json')).read_text())['results'] for k in ('balanced','validation')]
    for lang in LANG:
        assert abs(a[lang]['cut']-b[lang]['cut'])<1e-7
        for arm in ('scaled','packet','matched','apportioned'):
            for k in ('by_runo','all_sha256'):
                assert a[lang][arm][k]==b[lang][arm][k]
    print('Balanced replay agrees')


if __name__=='__main__':
    import sys
    compare() if 'compare' in sys.argv else main()
