"""Finite checks, bilingual plants and edit return statistics."""
from common import *


def tiny():
    # All pairs of binary words, with two distinct test wirings and
    # one distorted output. Include duplicate starts on both sides.
    r = rng('tiny')
    expected = {}
    n = 5
    words = list(itertools.product(range(2), repeat=n))
    corpus = bytes(c for w in words*2 for c in w)
    offsets = list(range(0, len(corpus), n))
    tests = []
    for i, (w1, w2) in enumerate(itertools.product(words, repeat=2)):
        (label, stop), frame, o = settings[i % 12]
        columns = r.sample(range(82), 2)
        marks = r.choices([0, 1], k=2)
        ys = [encode(w, stop, o, columns, marks) for w in (w1, w2)]
        if i % 3 == 2:
            yy = bytearray(ys[1])
            k = r.randrange(5)
            yy[k] = (yy[k]+1) % 82
            ys[1] = bytes(yy)
        tests.append((f't{i}', stop, o, ys, (w1, w2)))
    lev = ((3, 4, 5), (2, 4, 5))
    with (tmp/'tiny.in').open('w') as f:
        for tag, stop, o, ys, ws in tests:
            f.write(line([n, 1, 0]))
            for w in ws:
                put_book(f, bytes(w+w), [0, n])
            put_cell(f, tag, stop, o, ys, lev)
            table = tables(stop)[1-o]
            for mode in modes:
                ref = [set(), set(), set()]
                singles = [[set() for h in range(3)] for p in (0, 1)]
                for flags in itertools.product(([0, 1] if mode == 'free' else [modes.index(mode)]), repeat=2):
                    for h in range(3):
                        assoc = set()
                        for p in (0, 1):
                            a, local = 0, set()
                            for t in range(lev[p][h]):
                                c = ws[p][t]
                                local.add((c, int(table[81*t+a, ys[p][t]]), flags[c]))
                                a += flags[c]
                            if valid(local):
                                singles[p][h].add(frozenset(local))
                            assoc.update(local)
                        if valid(assoc):
                            ref[h].add(frozenset(assoc))
                expected[tag, mode] = (singles, ref)
    rows, meta = compare('tiny', 120)
    counts = [0, 0, 0]
    for (tag, mode), (singles, ref) in expected.items():
        cell = rows[tag][mode]
        for h in range(3):
            for p in (0, 1):
                size = len(singles[p][h])
                assert cell['sides'][p]['hits'][h][:2] == [2*int(size>0), 2*size]
            k = len(ref[h])
            assert cell['joins'][h] == [4*int(k>0), 4*k]
            counts[h] += int(k>0)
    return dict(**meta, passed=counts, decisions=len(expected)*3)


def valid(a):
    return len(a) == len({row[0] for row in a}) == len({row[1] for row in a})


def plants():
    records = []
    with (tmp/'plants.in').open('w') as f:
        for lang, size, text, offsets, _ in books():
            for i, ((label, stop), frame, o) in enumerate(settings*2):
                r = rng(f'plant/{lang}/{i}')
                tag = lang+str(i)
                cols = r.sample(range(82), size)
                b = r.choices([0, 1], k=size)
                j, k = r.sample(offsets, 2)
                u, v = text[j:j+64], text[k:k+64]
                typ = i % 6
                if typ == 0:
                    v = u
                if typ in (1, 2):
                    b = [typ-1]*size
                if typ == 3:
                    # Reorder two distinct words, preserving the total.
                    s = u.index(size-1)
                    t = u.index(size-1, s+1)
                    v = u[s+1:t+1]+u[:s+1]+u[t+1:]
                    assert u != v and sum(b[c] for c in u[:t+1]) == sum(b[c] for c in v[:t+1])
                other = cols.copy()
                if typ == 4:
                    # Same first letter, two incompatible columns at reset.
                    v = u[:1]+v[1:]
                    c = v[0]
                    other[c], other[(c+1) % size] = other[(c+1) % size], other[c]
                if typ == 5:
                    # Last letter first appears after a long common prefix.
                    spare = min(set(range(size))-set(u+v))
                    v = u[:63]+bytes([spare])
                ys = [encode(u, stop, o, cols, b), encode(v, stop, o, other, b)]
                B = list(i14.decks()[label])
                for p, y in enumerate(ys):
                    head = [B[74+6*p], 66, 5][:frame]
                    msg = w21.enc_sd(B, y, frame, head)
                    assert sd_check(B, msg, frame) == y
                f.write(line([64, 1, 0]))
                for w in (u, v):
                    put_book(f, w, [0])
                put_cell(f, tag, stop, o, ys)
                records.append([tag, typ, size-len(set(u+v))])
    rows, meta = compare('plants', 120)
    for tag, typ, spare in records:
        x = rows[tag]['free']
        assert all(side['hits'][2][0] == 1 for side in x['sides'])
        assert all(j[0] == int(typ != 4) for j in x['joins'])
        if typ in [1, 2]:
            assert rows[tag][modes[typ-1]]['joins'][2] == [1, 1]
        assert spare > 0
    return dict(**meta, tags=records, positive=sum(t != 4 for _, t, _ in records))


def forks():
    results = {}
    for lang, a, book, offsets, _ in books():
        for k in range(1, 5):
            r = rng(f'fork/{lang}/{k}')
            hist = np.zeros((2, 42), int)
            for cell, ((label, stop), frame, o) in enumerate(settings):
                B = np.array(list(i14.decks()[label]))
                pos = np.argsort(B)
                Q = tables(stop)[o]
                copies = len(range(cell, 2000, len(settings)))
                inputs, columns, flags = [], [], []
                for i in range(copies):
                    j = r.randrange(len(book)-79)
                    u = book[j:j+80]
                    while True:
                        s = r.randrange(len(book)-k+1)
                        change = book[s:s+k]
                        if change[0] != u[20] and change[-1] != u[19+k]:
                            break
                    inputs += [u, u[:20]+change+u[20+k:]]
                    columns.extend([r.sample(range(82), a)]*2)
                    flags.extend([r.choices([0, 1], k=a)]*2)
                w = np.frombuffer(b''.join(inputs), dtype='u1').reshape(-1, 80)
                idx = np.arange(len(w))
                x = np.asarray(columns)[idx[:, None], w]
                b = np.asarray(flags)[idx[:, None], w]
                cost = np.cumsum(b, axis=1)-b
                ys = Q[81*np.arange(80)+cost, x]
                wires = np.empty_like(ys)
                prev = pos[5] if frame == 3 else 0
                for t in range(80):
                    prev = ys[:, t]+(ys[:, t] >= prev)
                    wires[:, t] = B[prev]
                diff = wires[::2] != wires[1::2]
                assert np.all(diff[:, 20]) and not np.any(diff[:, :20])
                ret = np.full(copies, 41)
                for d in range(40, 0, -1):
                    ret[~diff[:, 20+d:24+d].any(axis=1)] = d
                changed = cost[::2, 20+k] != cost[1::2, 20+k]
                np.add.at(hist, (changed.astype(int), ret), 1)
                for p in range(4):
                    ref = encode(inputs[p], stop, o, columns[p], flags[p])
                    assert ref == bytes(ys[p])
                    head = [int(B[74]), 66, 5][:frame]
                    assert w21.enc_sd(B.tolist(), ref, frame, head)[frame:] == wires[p].tolist()
                for j in (0, 1):
                    a1, a2 = wires[2*j:2*j+2].tolist()
                    assert ret[j] == next((t for t in range(1, 41)
                                         if a1[20+t:24+t] == a2[20+t:24+t]), 41)
            assert int(hist.sum()) == 2000
            results[lang+str(k)] = hist.tolist()
    return results


if __name__ == '__main__':
    start = time.perf_counter()
    a, b = tiny(), plants()
    save('controls', dict(tiny=a, practice=b, forks=forks(), wall_including_forks=time.perf_counter()-start))
