"""Descriptive fork calibration. Neither language uses Eye traces here."""
from collections import Counter
import statistics
import time
from shared import IDS, L, base, book, rng, save, validate_deal


def trial_set(cid, arm, k, txt):
    c = L.Cell(cid)
    r = rng('fork', cid, arm, k)
    n = c.A
    pos = [c.B.index(v) for v in range(83)]
    ix = [[c.B[j + (j >= pos[prev])] for j in range(82)] for prev in range(83)]
    emit = [[q[u] for u in c.C] for q in c.Q]
    tape = c.tape
    N = 64
    counts = Counter()
    for rep in range(2000):
        i = r.randrange(len(txt)-N+1)
        a = txt[i:i+N]
        while True:
            j = r.randrange(len(txt)-k+1)
            sub = txt[j:j+k]
            if sub[0] != a[20] and sub[-1] != a[19+k]:
                break
        b = a[:20] + sub + a[20+k:]
        order = list(range(n))
        r.shuffle(order)
        first = r.randrange(n+1)
        if arm == 'F':
            tape = [r.randrange(n) for _ in range(N)]

        def wire(word):
            prev = c.first_prev()
            out = []
            for t, cur in enumerate(word):
                row = (order[word[t-1]] + tape[t]) % n if t else first
                prev = ix[prev][emit[row][cur]]
                out.append(prev)
            return out
        x, y = wire(a), wire(b)
        assert x[:20] == y[:20] and x[20] != y[20]
        run = 0
        score = 41
        for t in range(21, N):
            run = run+1 if x[t] == y[t] else 0
            if run == 4:
                score = t-23
                break
        if rep < 5:
            head = [base.C0[0], 66, 5][:c.frame]
            for word, z in ((a, x), (b, y)):
                assert L.encode_wire(c, head, first, order, tape, word) == head+z
            assert score == next((i for i in range(1, 41)
                                  if x[20+i:24+i] == y[20+i:24+i]), 41)
        counts[score] += 1
    return dict(median=statistics.median(counts.elements()), fast=sum(counts[i] for i in range(1, 5)),
                censored=counts[41], histogram=counts)


if __name__ == '__main__':
    start = time.process_time()
    validate_deal()
    rows = []
    for lang in base.LANGS:
        txt = book(lang)
        for cid in IDS:
            alt = cid - (4 if lang == 'EN27' else 0)
            assert L.CELLS[alt][2] == lang
            for arm in 'SF':
                rows.append(dict(cid=alt, lang=lang, arm=arm,
                                 k=[trial_set(alt, arm, k, txt) for k in range(1, 5)]))
    elapsed = time.process_time()-start
    save('forks', dict(reps=2000, cpu=elapsed, rows=rows))
    print(len(rows), elapsed)
