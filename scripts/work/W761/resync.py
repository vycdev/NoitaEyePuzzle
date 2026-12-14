"""W761 resync diagnostic (synthetic only): one-letter change, how many glyphs until the two outputs agree again."""
import json
import random
import statistics
import time
from collections import Counter

import w761lib as V

OUT = V.TR.ROOT / 'results/work/W761'
M = V.M
LEN = 110
TRIALS = 25


def main():
    rng = random.Random(7610)
    books = {lang: V.TR.book(lang) for lang in ('EN27', 'FI30')}
    res = {}
    allf = {'random_H': [], 'keyword_H': []}
    for conf in V.TR.configs():
        B, fp, F, Fi, J = V.TR.material(conf, max(V.TR.LENGTHS) - conf[1])
        for lang in ('EN27', 'FI30'):
            alpha = V.ALPHA[lang]
            A = len(alpha)
            for htype in ('random_H', 'keyword_H'):
                forks = []
                for _ in range(TRIALS):
                    S = rng.sample(range(M), A)
                    X = dict(zip(alpha, S))
                    if htype == 'random_H':
                        H = {g: rng.randrange(M) for g in range(83)}
                    else:
                        H = V.hkey(rng.choice(V.WORDS), B)
                    k = [0] * LEN
                    pos = rng.randrange(len(books[lang]) - LEN)
                    s1 = list(books[lang][pos:pos + LEN])
                    t0 = rng.randrange(5, 61)
                    s2 = list(s1)
                    s2[t0] = rng.choice([c for c in alpha if c != s1[t0]])
                    o1 = V.encode_panel(B, fp, J, k, H, [X[x] for x in s1])
                    o2 = V.encode_panel(B, fp, J, k, H, [X[x] for x in s2])
                    assert o1[:t0] == o2[:t0] and o1[t0] != o2[t0]
                    back = next((t for t in range(t0 + 1, LEN) if o1[t] == o2[t]), None)
                    if back is not None:
                        assert o1[back:] == o2[back:]
                    forks.append(None if back is None else back - t0)
                key = '%s/%s/%s' % (V.TR.label(conf), lang, htype)
                res[key] = forks
                allf[htype] += forks
    summ = {}
    for htype, f in allf.items():
        n = len(f)
        done = sorted(x for x in f if x is not None)
        never = sum(x is None for x in f)
        med = sorted([x if x is not None else 10 ** 6 for x in f])[n // 2]
        summ[htype] = dict(trials=n, within4=sum(x <= 4 for x in done), within4_share=round(sum(x <= 4 for x in done) / n, 4),
                           median=(med if med < 10 ** 6 else 'not rejoined'), not_rejoined=never,
                           not_rejoined_share=round(never / n, 4),
                           hist=dict(sorted(Counter(min(x, 50) for x in done).items())))
    (OUT / 'resync.json').write_text(json.dumps(dict(summary=summ, per_cell=res), separators=(',', ':')) + '\n')
    print(json.dumps(summ, indent=1))


if __name__ == '__main__':
    main()
