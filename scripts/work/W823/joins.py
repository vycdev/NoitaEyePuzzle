"""Late joint-only failures and positive twins, with a direct mark oracle."""
from common import *


def oracle(words, pair, stop, o):
    q = tables(stop)[1-o]
    records = {m: [[set() for _ in range(3)] for h in range(3)] for m in modes}
    alphabet = sorted(set(b''.join(words)))
    for flags in itertools.product((0, 1), repeat=len(alphabet)):
        marks = dict(zip(alphabet, flags))
        both = [set() for _ in range(3)]
        modes_here = ['free']
        if len(set(flags)) == 1:
            modes_here.append(modes[flags[0]])
        for p, w in enumerate(words):
            bindings = set()
            count = 0
            for t, c in enumerate(w):
                bindings.add((c, int(q[81*t+count, pair[p][t]]), marks[c]))
                count += marks[c]
                if t+1 in tiers[p]:
                    h = tiers[p].index(t+1)
                    both[h].update(bindings)
                    if legal(bindings):
                        for m in modes_here:
                            records[m][h][p].add(frozenset(bindings))
        for h, row in enumerate(both):
            if legal(row):
                for m in modes_here:
                    records[m][h][2].add(frozenset(row))
    return {m: [[len(u) for u in layer] for layer in grid] for m, grid in records.items()}


def legal(triples):
    return len(triples) == len({c for c, x, b in triples}) == len({x for c, x, b in triples})


def main():
    start = time.perf_counter()
    answers = {}
    counts = {}
    with (tmp/'joins.in').open('w') as f:
        for lang, size, _, _, _ in books():
            alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if lang == 'FI' else '')+' '
            # Restricted, disjoint alphabets let the independent check
            # enumerate all assignments instead of inferring marks.
            for i, ((label, s), frame, o) in enumerate(settings):
                r = rng('join/'+lang+'/'+str(i))
                base = ['TEEMETE', 'DADDYDAY'] if lang == 'EN' else ['YÖTYÖT', 'KALAKALA']
                left, right = [bytearray(alpha.index(c) for c in (w*16)[:64]) for w in base]
                x = r.sample(range(82), size)
                b = r.choices(range(2), k=size)
                l, h = alpha.index('S'), alpha.index('N')
                b[l] = b[h] = 0
                for kind in ['twin', 'mark', 'column', 'collision']:
                    w0, w1 = left.copy(), right.copy()
                    for t in (43, 48, 56, 63):
                        w0[t] = l
                    for t in (45, 50, 59, 61):
                        w1[t] = h if kind == 'collision' else l
                    cols = x.copy()
                    marks = b.copy()
                    if kind == 'mark':
                        marks[l] ^= 1
                    if kind == 'column':
                        cols[l] = min(set(range(82))-set(x))
                    if kind == 'collision':
                        cols[h], cols[l] = cols[l], cols[h]
                    pair = [encode(w0, s, o, x, b), encode(w1, s, o, cols, marks)]
                    tag = lang+str(i)+kind
                    answer = oracle([w0, w1], pair, s, o)
                    assert all(answer['free'][j][2] for j in (0, 1))
                    assert all(answer['free'][2][p] for p in (0, 1))
                    assert bool(answer['free'][2][2]) == (kind == 'twin')
                    answers[tag] = answer
                    counts[kind] = counts.get(kind, 0)+1
                    f.write(line([64, 1, 0]))
                    for p, w in enumerate([w0, w1]):
                        B = list(i14.decks()[label])
                        head = [B[74+6*p], 66, 5][:frame]
                        assert sd_check(B, w21.enc_sd(B, pair[p], frame, head), frame) == pair[p]
                        put_book(f, w*2, [0, 64])
                    put_cell(f, tag, s, o, pair)
    rows, meta = compare('joins', 90)
    assert rows.keys() == answers.keys()
    for tag, modes_here in answers.items():
        for m, test in modes_here.items():
            row = rows[tag][m]
            for h, (a, b, joint) in enumerate(test):
                assert row['sides'][0]['hits'][h][:2] == [2*int(a>0), 2*a]
                assert row['sides'][1]['hits'][h][:2] == [2*int(b>0), 2*b]
                assert row['joins'][h] == [4*int(joint>0), 4*joint]
    save('joins', dict(**meta, types=counts, wall=time.perf_counter()-start))


if __name__ == '__main__':
    main()
