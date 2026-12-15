"""Standalone all-nine W813 verifier. Only input: canonical trigrams.csv.
Run from the repo root, python3 -B scripts/work/W813/proof.py
All copies in each draw's half allowed. No C++ or saved outputs needed.
"""
import csv
import json
import time

N = 82
P = 2147483647
count = getattr(int, 'bit_count', lambda x: bin(x).count('1'))


def observations(draws, start):
    names = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
    panels = {name: [] for name in names}
    with open('data/derived/trigrams.csv', newline='') as f:
        for record in csv.DictReader(f):
            v = panels[record['message']]
            assert int(record['index']) == len(v)
            v.append(int(record['digits_base5'], 5))
    deck = list(range(83))
    for j in range(draws):
        i = N-j
        state = 234899046 * pow(16807, j+1, P) % P
        k = (2*i*state + P) // (2*P)
        deck[i], deck[k] = deck[k], deck[i]
    assert deck[74:] == [v[0] for v in panels.values()]
    assert state == {9:1465118639, 82:278659395, 83:1914101305}[draws]
    data = []
    for v in panels.values():
        assert v[1:3] == [66,5]
        prev = v[2] if start == 3 else deck[0]
        seq = []
        for j, glyph in enumerate(v[start:], 1):
            cards = deck.copy()
            cards.remove(prev)
            s = state * pow(16807, j, P) % P
            seq.append((cards.index(glyph), 2*s > P))
            prev = glyph
        data.append(seq)
    return data


def forbidden(data, length, drift):
    # Reference word [0,...,0,drift]. Any real word of this sum
    # rotates all visits of each phase by one common amount.
    high = [[N-1]*N for _ in range(length)]
    low = [[0]*N for _ in range(length)]
    for seq in data:
        b = 0
        for t,(rank,upper) in enumerate(seq):
            i = t % length
            b = (b + rank + (drift if i == length-1 else 0)) % N
            if upper:
                high[i][b] = min(high[i][b], rank)
            else:
                low[i][b] = max(low[i][b], rank)
    phases = []
    for hi,lo in zip(high,low):
        a,b = [0]*N,[0]*N
        for e in range(N):
            # x is the site index when the circle starts at e-x.
            # Need y > x for a first member, y < x for a last member.
            for x in range(hi[e], N):
                a[e-x] |= 1 << x
            for x in range(lo[e]+1):
                b[e-x] |= 1 << x
        phases.append(list(zip(a,b)))
    return sorted(phases,key=lambda row: -sum(count(a)+count(b) for a,b in row))


def exclude(data, length):
    tried = [0]*length

    def extend(depth, current):
        # Entries already disqualified at each cut remain disqualified.
        # Fewer than 23 first, 23 last or 46 distinct sites is fatal.
        if depth == length:
            raise ValueError('inconclusive cut test')
        tab = phases[depth]
        for offset in range(1 if depth == 0 else N):
            tried[depth] += 1
            added = []
            for _,cut,old_a,old_b in current:
                a,b = tab[cut-offset]
                a |= old_a
                b |= old_b
                score = max(2*count(a), 2*count(b), N+count(a & b))
                if score > 2*(N-23):
                    break
                added.append((score,cut,a,b))
            else:
                added.sort(reverse=True)
                extend(depth+1, added)

    # Pin one arbitrary phase. Rotating all offsets until the final
    # phase is zero is a bijection back to the required reference frame.
    for drift in range(N):
        phases = forbidden(data, length, drift)
        extend(0, [(0,c,0,0) for c in range(N)])
    return tried


def main():
    report = []
    for draws in (9,82,83):
        for start in (1,3):
            t0 = time.process_time()
            data = observations(draws,start)
            assert sum(map(len,data)) == (1027 if start == 1 else 1009)
            # Conditional only: one of three returns has disjoint
            # high arcs excluding both endpoints, so needs two letters.
            conflicts = []
            for c in (31,32,39):
                t = c-start
                y,upper = data[0][t]
                z,_ = data[1][t]
                diff = sum(q-p for (p,_),(q,_) in
                           zip(data[0][:t+1], data[1][:t+1])) % N
                if upper and z < diff and y < N-diff:
                    conflicts.append(c)
            assert conflicts
            # Periods 1,2,3 occur by repetition inside these three.
            tries = [exclude(data,L) for L in (4,5,6)]
            report.append(dict(draws=draws, start=start, conflicts=conflicts,
                               tried=tries,cpu=time.process_time()-t0))
            print(report[-1],flush=True)
    print(json.dumps(report))


if __name__ == '__main__':
    main()
