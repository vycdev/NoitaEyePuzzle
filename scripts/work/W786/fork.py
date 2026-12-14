"""Descriptive return lengths. All three readers see the same pair of rank streams."""
from statistics import median
import json
import time

import model as m
from practice import random_book


def trial(g, text, decks, j, k, i):
    n = 20+k+60
    start = g.randrange(len(text)-n+1)
    x = text[start:start+n]
    z = x[:]
    for t in range(20, 20+k):
        z[t] = (x[t]+g.randint(1, 26)) % 27
    stop = i%3
    pool, sig, spare = m.layout(stop, (i//3)%2, (i//6)%2, 'WI'[(i//12)%2])
    B = decks[m.STOPS[stop][0]]
    tags, book = random_book(g, pool)
    owner = g.randrange(81)
    H = {}
    letters = g.sample(range(27), 27)

    def ranks(row):
        y = []
        for t, c in enumerate(row):
            h = 0
            if t > j:
                key = row[t-j], row[t-j-1]
                if key not in H:
                    H[key] = g.randrange(3)
                h = H[key]
            a = book[letters[c], sig[t][h]]
            y.append(81 if a == owner and spare[t] else a)
        return y

    a, b = ranks(x), ranks(z)
    assert a[:20] == b[:20] and a[20] != b[20] and a[21+k+j:] == b[21+k+j:]
    lengths = []
    for rule in [('SD', 'c1'), ('M', 'F3U0'), ('M', 'F3U1')]:
        u, v = (m.w.encode(B, y, rule, [50])[1:] for y in (a, b))
        assert u[:20] == v[:20] and u[20] != v[20]
        n4 = m.v.x_q(u, v, 4)
        other = next((h for h in range(1, 41) if u[20+h:24+h] == v[20+h:24+h]), 41)
        assert n4 == other
        lengths.append(n4)
    return lengths


def main():
    start = time.process_time()
    decks = m.w.load_decks()
    results = {}
    for lang, text in m.books().items():
        for j in m.v.JS:
            for k in range(1, 5):
                g = m.rng('fork', lang, j, k)
                samples = [trial(g, text, decks, j, k, i) for i in range(2000)]
                for rule, values in zip(('SD','U0','U1'), zip(*samples)):
                    results[f'{lang}/{rule}/{j}/{k}'] = [median(values), sum(v <= 4 for v in values), values.count(41)]
            print(lang, j, time.process_time()-start, flush=True)
    (m.OUT/'fork.json').write_text(json.dumps(dict(cpu=time.process_time()-start, trials=2000,
        columns=['median', 'within4', 'censored'], results=results), indent=1)+'\n')


if __name__ == '__main__':
    main()
