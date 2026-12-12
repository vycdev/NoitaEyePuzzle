"""Exact anonymous capacity for first-visit Mealy rules. Run from repository root."""
import hashlib
import itertools as it
import json
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, 'scripts/work/W539')
import screen as w539

OUT = Path('results/work/W553')
TABLES = list(it.product(range(4), repeat=4))
STARTS = list(it.product(range(2), repeat=9))
pop = getattr(int, 'bit_count', lambda x: bin(x).count('1'))


def seed(arm, case):
    return random.Random(int.from_bytes(hashlib.sha256(f'W553|{arm}|{case}'.encode()).digest(), 'big'))


def scan(row, table, state, p=0, n=83):
    # Last clocks as bits. Pile 0 holds cards last sent to the front.
    last, piles, rows, word = {}, [0, 0], [], ''
    for t, g in enumerate(row):
        a = last.get(g, -1)
        if a < 0:
            lo, hi = pop(piles[0]), n-1-pop(piles[1])
        else:
            side = int(bool(piles[1] & (1 << a)))
            d = pop(piles[side] >> (a+1))
            lo = hi = n-1-d if side else d
            piles[side] ^= 1 << a
        rows.append((lo, hi, p, t, a))
        end, state = divmod(table[2*state + int(a >= 0)], 2)
        word += 'FB'[end]
        last[g] = t
        piles[end] |= 1 << t
    return rows, word


def replay(row, table, state, p=0, n=83):
    # Construct transducer as maps, independent of last-clock calculation.
    steps = dict(zip(it.product(range(len(table)//2), ('new', 'old')),
                     ['F0 F1 B0 B1'.split()[x] for x in table]))
    word = ''
    for t, g in enumerate(row):
        side, target = steps[state, 'old' if g in row[:t] else 'new']
        state = int(target)
        word += side
    return [(l, h, p, t, a) for l, h, _, t, a in w539.piles([row], word, n)], word


def reduce_rows(rows):
    mask, gaps = 0, []
    for l, h, _, _, a in rows:
        if a >= 0:
            mask |= 1 << l
        else:
            gaps.append((h, -l))
    # A containing interval never adds a constraint.
    reduced, left = [], -1
    for h, neg in sorted(gaps):
        if -neg > left:
            left = -neg
            bits = (2 << h) - (1 << left)
            if not bits & mask:
                reduced.append((h, bits))
    return mask, reduced


def reverse_rows(rows):
    points = {l for l,h,p,t,a in rows if a >= 0}
    gaps = set()
    for l,h,p,t,a in rows:
        if a < 0 and not any(l <= x <= h for x in points):
            gaps.add((l,h))
    return points, gaps


def score(parts):
    forced = 0
    for mask, _ in parts:
        forced |= mask
    points = forced
    for h, bits in sorted(x for _, gaps in parts for x in gaps):
        if not bits & points:
            points |= 1 << h
    return pop(forced), pop(points)


def reverse(parts):
    points = set.union(*(part[0] for part in parts))
    bound, count = 83, len(points)
    for l,h in sorted(set.union(*(part[1] for part in parts)), reverse=True):
        if h < bound and not any(l <= x <= h for x in points):
            bound = l
            count += 1
    return len(points), count


def certificate(rows, n=83):
    solution = w539.solve(rows)
    w539.verify(rows, solution, n)
    assert score([reduce_rows(rows)]) == reverse([reverse_rows(rows)]) == (
        solution['returns'], solution['complete'])
    return solution


def tiny():
    stats = []
    for n in range(1,6):
        banks = [set(s) for k in range(n+1) for s in it.combinations(range(n),k)]
        physical = patterns = machines = 0
        for size in range(6):
            by_pattern = {}
            for ends in it.product('FB', repeat=size):
                word = ''.join(ends)
                for sites in it.product(range(n),repeat=size):
                    deck, names, seq = list(range(n)), {}, []
                    for r, end in zip(sites, ends):
                        g = deck.pop(r)
                        seq.append(names.setdefault(g, len(names)))
                        deck.insert(n-1 if end == 'B' else 0, g)
                    by_pattern.setdefault(tuple(seq), {}).setdefault(word, set()).add(sites)
                    physical += 1
            for seq, words in by_pattern.items():
                expected = {}
                assert len(words) == 2**size
                for word, walks in words.items():
                    rows = w539.piles([seq], word, n)
                    assert walks == set(it.product(*(range(l,h+1) for l,h,*_ in rows)))
                    minimum = next(len(b) for b in banks if any(b.issuperset(v) for v in walks))
                    assert minimum == certificate(rows,n)['complete']
                    expected[word] = rows
                    patterns += 1
                for table, start in it.product(TABLES, range(2)):
                    rows, word = scan(seq, table, start, n=n)
                    assert (rows, word) == replay(seq, table, start, n=n)
                    assert rows == expected[word]
                    machines += 1
        stats.append([n,physical,physical*math.factorial(n),patterns,machines])
    return stats


def plant(i):
    rng = seed('plant',i)
    k = 27 if i%2 == 0 else 30
    bank = sorted(rng.sample(range(83), k))
    table = TABLES[i*255] if i < 2 else rng.choice(TABLES)
    starts = rng.choice(STARTS)
    packet, sites = [], []
    for length, state in zip(w539.LENGTHS, starts):
        deck = list(range(83))
        rng.shuffle(deck)
        first = rng.choice(bank)
        j = deck.index(66)
        deck[j], deck[first] = deck[first], deck[j]
        row, reads = [], []
        for t in range(length):
            r = first if not t else rng.choice(bank)
            while t and deck[r] == row[-1]:
                r = rng.choice(bank)
            g = deck.pop(r)
            action = table[state*2 + (g in row)]
            deck.insert(0 if action < 2 else 82, g)
            state = action%2
            row.append(g)
            reads.append(r)
        packet.append(row)
        sites.extend(reads)
    return packet, sites, table, starts, bank


def controls():
    out = []
    for i in range(24):
        packet, sites, table, starts, bank = plant(i)
        rows = []
        for p,(row,s) in enumerate(zip(packet,starts)):
            assert row[0] == 66 and all(a != b for a,b in zip(row,row[1:]))
            a = scan(row,table,s,p)
            assert a == replay(row,table,s,p)
            rows.extend(a[0])
        assert all(r in bank and l <= r <= h for r,(l,h,*_) in zip(sites,rows))
        assert len(rows) == len(sites) == 1027
        sol = certificate(rows)
        assert sol['complete'] <= len(bank)
        x = next(l for l,h,p,t,a in rows if a >= 0)
        misses = []
        for bad in (sol['points'][:-1], set(bank)-{x}):
            misses.append(sum(not any(l <= r <= h for r in bad) for l,h,*_ in rows))
        assert min(misses) > 0
        out.append(dict(case=i, table=table, starts=starts, bank=len(bank),
                        used=len(set(sites)), demand=sol['complete'], forced=sol['returns'],
                        removed=x, uncovered=misses))
    return out


def eyes():
    packet = w539.eyes()
    hist, per_table, best = Counter(), [], {}
    private = [83]*9
    for table in TABLES:
        left, right, raw = [], [], []
        for p,row in enumerate(packet):
            for state in range(2):
                rows, word = scan(row,table,state,p)
                assert (rows,word) == replay(row,table,state,p)
                raw.append(rows)
                left.append(reduce_rows(rows))
                right.append(reverse_rows(rows))
                private[p] = min(private[p],score(left[-1:])[1])
        choices = []
        for start in STARTS:
            idx = [2*j+s for j,s in enumerate(start)]
            costs = score([left[j] for j in idx])
            assert costs == reverse([right[j] for j in idx])
            hist[costs] += 1
            choices.append(costs)
            for k,name in enumerate(('returns','complete')):
                if name not in best or costs[k] < best[name]['solution'][name]:
                    sol = certificate([r for j in idx for r in raw[j]])
                    best[name] = dict(table=table, starts=start, solution=sol)
        per_table.append([min(col) for col in zip(*choices)])
    assert sum(hist.values()) == 131072 and per_table[0] == per_table[-1] == [59,60]
    return dict(best=best, histogram=[[a,b,v] for (a,b),v in sorted(hist.items())],
                per_table=per_table, private=private,
                passes={k:sum(v for (_,b),v in hist.items() if b<=k) for k in (27,30)})


if __name__ == '__main__':
    assert __debug__
    for f in [tiny,controls,eyes]:
        t = time.monotonic()
        result = f()
        dt = time.monotonic()-t
        (OUT/(f.__name__+'.json')).write_text(json.dumps(result, separators=(',',':'))+'\n')
        print(f.__name__, dt, str(result)[:180],flush=True)
