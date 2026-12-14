"""W746 fixed menu. Run from repository root with -B and assertions enabled."""
from collections import Counter
from itertools import product
from random import Random
from time import process_time, monotonic
import sys

import difference as D
import traces as T


def palette(lang, rule):
    return T.L.colmap(rule, len(T.L.ALPHA[lang]))


def literal(conf, wires, ev, lang, rule, word):
    start = conf[1]
    B, fp, _, _, J = T.material(conf, max(map(len, wires))-start)
    alpha = T.L.keyed(word, lang)
    inv = dict(zip(palette(lang, rule), alpha))
    key = [ord(c) % 82 for c in word.upper()]
    h = {g: key[i % len(key)] for i, g in enumerate(B)}
    # Forward codebook, independent of the inverse.
    base = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if lang == 'FI30' else '')+' '
    order = ''.join(dict.fromkeys(c for c in word.upper()+base if c in base))
    codes = {c: (j if rule == 'id' else j*82//len(order)) for j, c in enumerate(order)}
    first, complete = [], {}
    for p, seq in enumerate(ev):
        out = wires[p][:start]
        prev = fp
        text = ''
        for t, (g, z) in enumerate(seq):
            x = inv.get((z-h[g]-key[t % len(key)]) % 82)
            d = ord(word[B.index(prev) % len(word)])+ord(word[t % len(word)])
            row = B.copy()
            row.remove(prev)
            if x is None:
                assert wires[p][t+start] not in {row[J[t][(c+d) % 82]] for c in codes.values()}
                break
            prev = row[J[t][(codes[x]+d) % 82]]
            out.append(prev)
            text += x
        assert out == wires[p][:len(out)]
        first.append(len(out) if len(out) < len(wires[p]) else None)
        if first[-1] is None:
            complete[p] = text
    return first, complete


def controls():
    rng = Random(746)
    stats = Counter()
    def tiny(m, edges, nv):
        rel = {a: set(D.members(b)) for a, b in edges.items()}
        expected = any(all((v[a]-v[b]) % m in s for (a, b), s in rel.items())
                       for v in product(range(m), repeat=nv))
        decision, sol = D.decide(m, edges, rel)
        assert decision['status'] != 'UNKNOWN' and (sol is not None) == expected
        stats['tiny_'+decision['status']] += 1
        return decision
    square = [(0, 2), (0, 3), (1, 2), (1, 3)]
    for masks in product(range(8), repeat=4):
        tiny(3, dict(zip(square, masks)), 4)
    for m in (2, 4, 5, 6):
        for _ in range(50):
            edges = {(a, b): rng.randrange(1, 1 << m) for a in range(5)
                     for b in range(a+1, 5) if rng.random() < .6}
            tiny(m, edges, 5)
    assert tiny(4, {(0, 1): 2, (2, 3): 6}, 4)['status'] == 'SAT'
    # K4 is not three-colourable, but every edge extends across each triangle.
    clique = {(a, b): 6 for a in range(4) for b in range(a+1, 4)}
    assert tiny(3, clique, 4)['status'] == 'cover'
    assert D.decide(3, clique, {e: {1, 2} for e in clique}, limit=0)[0]['status'] == 'UNKNOWN'
    # Real palette: each pair z=d,d+26 forces the shift d exactly.
    fake = [[(0, 0), (0, 0)], [(0, 26), (0, 26)], [(1, 0), (1, 1)], [(1, 26), (1, 27)]]
    e = T.constraints(fake, 1, range(27), 'free')
    assert all(v.bit_count() == 1 for v in e.values())
    stats['cycle'] = D.decide(82, e, T.reverse_constraints(fake, 1, range(27), 'free'))[0]['status']
    assert stats['cycle'] == 'empty'
    books = {lang: T.book(lang) for lang in T.BOOKS}
    for conf in T.configs():
        start = conf[1]
        B, fp, F, _, _ = T.material(conf, max(T.LENGTHS)-start)
        for lang, rule in T.CELLS:
            for word in T.WORDS:
                original = books[lang]
                text = []
                for n in T.LENGTHS:
                    pos = rng.randrange(len(original)-n)
                    text.append(list(original[pos:pos+n-start]))
                for p, q, a, n in T.RUNS:
                    text[q][a-start:a+n-start] = text[p][a-start:a+n-start]
                alpha = T.L.keyed(word, lang)
                C = palette(lang, rule)
                def plant(h, k):
                    wires = []
                    for panel, s in enumerate(text):
                        w = [T.L.C0[panel], 66, 5][:start]
                        prev = fp
                        for t, x in enumerate(s):
                            z = (h[prev]+k[t]+C[alpha.index(x)]) % 82
                            rank = int(F[t, z])
                            prev = B[rank+(B.index(prev) <= rank)]
                            w.append(prev)
                        wires.append(w)
                    return wires
                h = {g: ord(word[i % len(word)]) for i, g in enumerate(B)}
                k = [ord(word[t % len(word)]) for t in range(len(F))]
                w = plant(h, k)
                ev, _ = T.trace(conf, w)
                first, complete = literal(conf, w, ev, lang, rule, word)
                assert first == [None]*9 and [complete[p] for p in range(9)] == [''.join(s) for s in text]
                stats['literal_packets'] += 1
                if word != T.WORDS[-1]:
                    continue
                h = {g: rng.randrange(82) for g in B}
                k = [rng.randrange(82) for _ in F]
                while any(k[d:] == k[:-d] for d in range(1, len(k))):
                    stats["periodic_redraws"] += 1
                    k = [rng.randrange(82) for _ in F]
                w = plant(h, k)
                ev, back = T.trace(conf, w)
                sol = h | {83+t: -x % 82 for t, x in enumerate(k)}
                for arm in ('free', 'copies'):
                    edges = T.constraints(ev, start, C, arm)
                    rev = T.reverse_constraints(back, start, C, arm)
                    assert all((sol[a]-sol[b]) % 82 in set(D.members(mask))
                               for (a, b), mask in edges.items())
                    D.verify(82, rev, sol, None)
                    T.replay(conf, w, sol, C, arm)
                stats['nonperiodic_packets'] += 1
    return dict(stats)


def screen():
    wires = T.inputs()
    firsts, complete, traces, cells = {}, {}, {}, {}
    for conf in T.configs():
        name, start = T.label(conf), conf[1]
        ev, back = T.trace(conf, wires)
        groups = T.grouped(ev)
        traces[name] = dict(events=sum(map(len, ev)), groups=len(groups),
                            sizes=Counter(len(set(z for p, z in group)) for group in groups.values()))
        for lang, rule in T.CELLS:
            cell = '/'.join((name, lang, rule))
            for word in T.WORDS:
                key = cell+'/'+word
                firsts[key], full = literal(conf, wires, ev, lang, rule, word)
                if full:
                    complete[key] = full
            C = palette(lang, rule)
            result = cells[cell] = {}
            for arm in ('free', 'copies', 'equations'):
                if arm == 'equations' and arm in traces[name]:
                    continue
                edges = T.constraints(ev, start, C, arm)
                rev = T.reverse_constraints(back, start, C, arm)
                verdict, sol = D.decide(82, edges, rev)
                if sol is not None:
                    T.replay(conf, wires, sol, C, arm)
                if arm == 'equations':
                    traces[name][arm] = verdict | dict(nontrivial=sum(a != b for a,b in edges))
                else:
                    result[arm] = verdict
                if arm == 'free':
                    result['empty_groups'] = [[g, v-83+start, groups[g, v]]
                                              for (g, v), b in sorted(edges.items(), key=lambda i:i[0][1])
                                              if not b]
    T.save('first_invalid_wire', firsts)
    print('Complete panels', complete)
    print('free', Counter(r['free']['status'] for r in cells.values()))
    print('copies', Counter(r['copies']['status'] for r in cells.values()))
    print('equations', Counter(r['equations']['status'] for r in traces.values()))
    print('max prefix', max(i+1-int(key.split('/')[1][1])-1 for key, row in firsts.items()
                            for i in row if i is not None))
    return dict(pins=T.pins(), lengths=list(map(len, wires)), traces=traces, cells=cells,
                complete=complete)


if __name__ == '__main__':
    assert __debug__
    for part in sys.argv[1:] or ('controls', 'screen'):
        cpu, wall = process_time(), monotonic()
        result = {'controls': controls, 'screen': screen}[part]()
        result.update(cpu=process_time()-cpu, wall=monotonic()-wall)
        print(part, result if part == 'controls' else (result['cpu'], result['wall']))
        T.save(part, result)
