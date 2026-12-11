"""Exact exposure before joint rejection. Multiplicities count start tuples."""
from collections import Counter
from itertools import product
from math import prod
from time import perf_counter
import json
from plants import source, OUT, L
from screen import MID


def features(seq, interior, symbols, train):
    all_bits = sum(1<<j for j,c in enumerate(symbols) if c in seq)
    if train:
        return (all_bits,tuple(min(4,interior.count(c)) for c in symbols))
    return (all_bits,sum(1<<j for j,c in enumerate(symbols) if c in interior))


def tables(src, symbols, mid):
    stream = ''.join(w[0] for w in src)
    positions = []
    pos = 0
    for word in src[:len(src)-max(L)+1]:
        positions.append(pos)
        pos += len(word[0])
    tables = []
    for j,n in enumerate(L):
        # Runs of intact centers, concatenated only for counting individual signs.
        idx = mid[j]
        ranges = list(zip([x for x in idx if x-1 not in idx],
                          [x+1 for x in idx if x+1 not in idx]))
        hist = Counter()
        for p in positions:
            seq = stream[p:p+n]
            inside = ''.join(seq[a:b] for a,b in ranges)
            hist[features(seq,inside,symbols,j<6)] += 1
        tables.append(hist)
    return tables


def exact(tables):
    state = Counter({(0,(0,0,0,0)):1})
    for table in tables[:6]:
        nxt = Counter()
        for (seen,counts),w in state.items():
            for (marks,extra),n in table.items():
                key = (seen|marks,tuple(min(4,x+y) for x,y in zip(counts,extra)))
                nxt[key] += w*n
        state = nxt
    train = Counter()
    for (seen,counts),n in state.items():
        enabled = sum(1<<i for i,t in enumerate(counts) if t==4)
        train[seen,enabled] += n
    ans = Counter()
    for pool in ('all','qualified'):
        for (seen,enabled),w in train.items():
            labels = enabled if pool=='qualified' else 15
            held = Counter({(seen,0):w})
            for table in tables[6:]:
                nxt = Counter()
                for (marks,hits),n in held.items():
                    for (bits,mid),m in table.items():
                        nxt[marks|bits,hits+bool(mid&labels)] += n*m
                held = nxt
            for (marks,hits),n in held.items():
                if pool=='all':
                    ans['total'] += n
                    if marks==15:
                        ans['covered'] += n
                if hits>=2:
                    ans[pool] += n
                    if marks==15:
                        ans[pool+'_covered'] += n
    assert ans['total']==prod(sum(t.values()) for t in tables)
    # Independent inclusion-exclusion on missing signs.
    assert ans['covered']==sum((-1)**bin(mask).count('1')*prod(
        sum(n for (bits,_),n in t.items() if not bits&mask) for t in tables)
        for mask in range(16))
    return ans


def check():
    deck = ['ABCD','ACCA','BDCD']
    tables = [Counter(features(s,s[1:3],'ABCD',j<6) for s in deck) for j in range(9)]
    direct = Counter()
    for rows in product(deck, repeat=9):
        covered = set(''.join(rows))==set('ABCD')
        direct['total'] += 1
        direct['covered'] += covered
        tr = Counter(''.join(s[1:3] for s in rows[:6]))
        for mode,cut in [('all',0),('qualified',4)]:
            if sum(any(tr[x]>=cut for x in s[1:3]) for s in rows[6:])>=2:
                direct[mode] += 1
                direct[mode+'_covered'] += covered
    # Compare as numerical functions under Python 3.9 as well.
    ref = exact(tables)
    assert all(ref[k]==direct[k] for k in ref.keys()|direct.keys())


if __name__ == '__main__':
    begin = perf_counter()
    check()
    results = {}
    for lang in ['EN','FI']:
        stats,src = source(lang)
        for mask,mid in [('mask',MID),('full',[range(1,n-1) for n in L])]:
            dist = tables(src,''.join(stats['top']).upper(),mid)
            counts = exact(dist)
            ratios = {mode:[counts[mode]/counts['total'],
                            counts[mode+'_covered']/counts['covered']]
                      for mode in ('all','qualified')}
            results[lang+mask] = dict(starts=sum(dist[0].values()),counts=counts,ratios=ratios)
            print(lang,mask,counts['covered']/counts['total'],ratios,flush=True)
    (OUT/'census.json').write_text(json.dumps(results))
    print(perf_counter()-begin)
