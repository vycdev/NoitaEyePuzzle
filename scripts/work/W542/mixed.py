"""Complementary senses only. Primary trial is retained unmodified in trial.json."""
import json
import time
from grille import (MENU, OUT, checks, decode, display, encode, packet,
                    path, score, shuffle)
from nulls import evaluate, read

MIX = [s+('-' if s[-1]=='+' else '+') for s in MENU]


def run():
    t = time.perf_counter()
    saved = json.loads((OUT/'trial.json').read_text())
    full,chart,rows = packet()
    head = chart.index(66)
    plants = checks(head,MIX)
    for s in MIX:
        for b in range(4):
            route = path(s[:4],b,36)
            for n in range(1,37):
                order = [x for i in [0,27,18,9] for x in route[i:i+9] if x<n]
                assert path(s,b,n)==order
    maxima = []
    top = -1
    for case in range(200):
        wires = shuffle(rows,head,case) if case else rows
        primary = list(map(max,evaluate(wires)))
        assert max(primary)==(saved['null'][case-1] if case else max(map(max,saved['eye'].values())))
        scores = {}
        for s in MIX:
            plain = [decode(w,s) for w in wires]
            scores[s] = list(map(score,plain))
            for w,x,r in zip(wires,plain,full):
                assert bytes(x)==read(w,s)
                assert [r[0],chart[head]]+[chart[i] for i in encode(x,s)] == (
                    r[:2]+[chart[i] for i in w] if case else r)
            if not case:
                display(s,plain)
        if not case:
            eye = scores
            assert len({tuple(read(w,s) for w in wires) for s in MENU+MIX})==24
        all_scores = primary+list(map(max,scores.values()))
        maxima.append(max(all_scores))
        if case and maxima[-1]>top:
            top = maxima[-1]
            best = (case,(MENU+MIX)[all_scores.index(top)],wires)
    k,s,wires = best
    print('Null',k,s)
    display(s,[decode(w,s) for w in wires])
    result = dict(eye=eye,plants=plants,peak=maxima[0],p=sum(v>=maxima[0] for v in maxima)/200,
                  strongest=[k,s,top],seconds=time.perf_counter()-t)
    print(result)
    (OUT/'mixed.json').write_text(json.dumps(dict(result,null=maxima[1:]),indent=2)+'\n')


if __name__=='__main__':
    run()
