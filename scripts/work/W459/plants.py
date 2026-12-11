"""Run from repository root with python3 -B. No target label input."""
import json
import random
import re
import unicodedata
from collections import Counter
from pathlib import Path
from time import perf_counter

OUT = Path('results/work/W459')
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
L = [98, 102, 117, 101, 136, 123, 118, 119, 113]
BOOK = dict(EN='english_pg5186', FI='finnish_pg7000')


def words(lang, split=16):
    s = Path('data/reference_texts/kalevala_'+BOOK[lang]+'.txt').read_text('utf-8-sig')
    runos = re.split(r'(?m)^(?:RUNE [IVXL]+\.| +\w+ runo) *$', s)[1:]
    assert len(runos) == 50
    runos[-1] = runos[-1].split('GLOSSARY' if lang == 'EN' else '*** END OF')[0]
    for i, r in enumerate(runos):
        if lang == 'EN':
            r = r.strip().split('\n', 1)[1]
        r = ''.join(c if lang == 'FI' and c in 'äö' else
                    unicodedata.normalize('NFD', c)[0] for c in r.lower())
        runos[i] = re.findall('[a-zäö]+', r)
    return sum(runos[:split], []), sum(runos[split:], [])


def sites(w, vowels):
    i = 1
    while i < len(w)-2:
        if w[i] == w[i+1] and w[i] not in vowels:
            yield i
            i += 1
        i += 1


def source(lang):
    dev, test = words(lang)
    vowels = 'aeiou' + ('yäö' if lang == 'FI' else '')
    def scan(ws):
        return Counter(w[i] for w in ws for i in sites(w, vowels))
    counts = scan(dev)
    top = sorted(counts, key=lambda x: (-counts[x], x))[:4]
    def code(w):
        marked = list(sites(w, vowels))
        d, o = list(w), list(w)
        for i in reversed(marked):
            del o[i+1]
            if w[i] in top:
                d[i:i+2] = w[i].upper()
        return ''.join(d), ''.join(o), w
    return dict(dev=counts, test=scan(test), top=top, words=[len(dev), len(test)]), [
        code(w) for w in test]


def match(counts, pools, targets):
    options = []
    for t in targets:
        choices = []
        for c, p in pools.items():
            n = len(p)+1
            q, r = divmod(counts[c], n)
            if q and t in (q, q+bool(r)):
                choices.append((c, 0 if t > q else r))
        options.append(choices)

    def visit(path):
        if len(path) == 4:
            return path
        for c, i in options[len(path)]:
            if all(x != c for x, _ in path):
                found = visit(path+[(c, i)])
                if found:
                    return found
    return visit([])


def draw(rng, src, top, randomized=False):
    offsets = [rng.randrange(len(src)-max(L)+1) for _ in L]
    seq = [[''.join(w[a] for w in src[i:i+n])[:n] for i, n in zip(offsets, L)]
           for a in range(3)]
    counts = [Counter(''.join(s)) for s in seq]
    targets = [counts[0][c.upper()] for c in top]
    if min(targets) == 0:
        return 'absent'
    letters = sorted(set.union(*(set(x) for x in counts)) - set(''.join(top).upper()))
    if randomized:
        rng.shuffle(letters)
    cap = {c:min(x[c] for x in counts) for c in letters}
    if not min(cap.values()):
        return 'support'
    ranks = rng.sample(range(83), 83)
    pools = {c:[] for c in letters}
    for rank, c in zip(ranks[4:], (c for j in range(79) for c in letters if cap[c] > j)):
        pools[c].append(rank)
    keys = [{**pools, **{c.upper():[k] for c,k in zip(top,ranks)}}]
    for cnt in counts[1:]:
        hosts = match(cnt, pools, targets)
        if not hosts:
            return 'matching'
        key = {c:p[:] for c,p in pools.items()}
        for (c,i), k in zip(hosts,ranks):
            key[c].insert(i,k)
        keys.append(key)
    panels = []
    for key, strings in zip(keys, seq):
        pos = Counter()
        out = []
        for s in strings:
            row = []
            for c in s:
                row.append(key[c][pos[c] % len(key[c])])
                pos[c] += 1
            out.append(row)
        counts_out = Counter(sum(out, []))
        assert [counts_out[k] for k in ranks[:4]] == targets
        if len(counts_out) != 83:
            return 'coverage'
        if any(x == y for row in out for x,y in zip([66]+row,row)):
            return 'adjacent'
        panels.append(out)
    return dict(offsets=offsets, reserved=ranks[:4], counts=targets, keys=keys), panels


def generate(seed=459, size=24, sampler=draw):
    rng = random.Random(seed)
    summary, packets = {}, {}
    for lang in BOOK:
        stats, src = source(lang)
        summary[lang] = dict(stats=stats, trials=[])
        for i in range(size):
            reasons = Counter()
            rec = dict(reject=reasons)
            summary[lang]['trials'].append(rec)
            for _ in range(128):
                result = sampler(rng, src, stats['top'])
                if isinstance(result, str):
                    reasons[result] += 1
                else:
                    meta, panels = result
                    rec.update(meta)
                    packets[lang+str(i)] = panels
                    break
        print(lang, stats, sum(('keys' in t) for t in summary[lang]['trials']),
              sum((t['reject'] for t in summary[lang]['trials']), Counter()))
    return summary, packets


if __name__ == '__main__':
    start = perf_counter()
    meta, data = generate()
    (OUT/'plants.json').write_text(json.dumps(meta))
    print(perf_counter()-start)
