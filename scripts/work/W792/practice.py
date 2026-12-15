"""Exact tiny comparisons, full EN27 practice cases and matched controls."""
from collections import Counter
import itertools
from random import Random
import subprocess
import sys
import unicodedata

from common import (CELLS, GEN, EXES, W, controls, frames, earlier, event_list, physical,
                    label, pair, verify, write, cpu)


def encode(n, rng, source, book, deck, j, d, g, signs=None):
    letters, tags, profiles = book
    options = {}
    for r, key in enumerate(zip(letters, tags)):
        options.setdefault(key, []).append(r)
    y, cards, used = [], [], Counter()
    for line in source:
        z, body = [], []
        stack = list(deck)
        for t, letter in enumerate(line):
            if t < 2:
                tag = rng.randrange(3)
            else:
                bit = profiles[line[t-j]][0]
                value = profiles[line[t-3+j]][1+bit]
                digit = d[t] if signs is None else d[t]*signs[body[-1]]
                tag = (value + digit + g[body[-1]]) % 3
            ranks = options[letter, tag]
            rank = ranks[used[letter, tag] % len(ranks)]
            used[letter, tag] += 1
            z.append(rank)
            r = rank+1
            stack[0], stack[r] = stack[r], stack[0]
            stack[1:] = stack[1+r:] + stack[1:1+r]
            body.append(stack[0])
        assert body == physical(deck, z)
        y.append(z)
        cards.append(body)
    return y, cards


def books_for(n):
    # W738 names the quartet q, leaving letter q-1 unused. Use dense names.
    q = (n-1)//3
    return [([min(i, q-1) for i in letters], tags) for letters, tags in earlier.groupings(n, 3)]


def exact(n, cases):
    books = books_for(n)
    assert len(books) == (36 if n == 4 else 7560)
    lines = [f'{n} {len(books)} {len(cases)}']
    for letters, tags in books:
        lines.append(' '.join(map(str, letters+list(tags))))
    for ev, d, packet, kind in cases:
        lines.append(str(len(ev)))
        lines.extend(f'{a} {s} {o} {g} {d[t]}' for t,a,s,o,g in ev)
    proc = subprocess.run([GEN/'enumerate'], input='\n'.join(lines)+'\n',
                          text=True, capture_output=True, check=True)
    counts = list(map(int, proc.stdout.split()))
    assert len(counts) == len(cases)
    return counts


def tiny():
    rng = Random(792)
    receipt = {}
    for n in (4, 7):
        start = cpu()
        groups = books_for(n)
        cases = []
        def add(kind, deck, j, d, y, cards=None):
            if cards is None:
                cards = [physical(deck, row) for row in y]
            cases.append((event_list(y, cards, j), d, (deck, y, cards, j), kind))
        for j in (1, 2):
            # With r=n, the top alternates. g[1] = g[3], but d[2] != d[4].
            # With r=1, those predecessors differ. Same constant rank pattern.
            add('clash', list(range(n+1)), j, [0,0,0,0,1], [[n-1]*5])
            add('distinct', list(range(n+1)), j, [0,0,0,0,1], [[0]*5])
            if n == 4:
                for z in itertools.product(range(n), repeat=4):
                    for delta in range(3):
                        add('all4', list(range(n+1)), j, [0,0,0,delta], [list(z)])
            for k in range(32):
                deck = list(range(n+1))
                rng.shuffle(deck)
                d = [rng.randrange(3) for _ in range(19)]
                lengths = [rng.randrange(6,20) for _ in range(2+k%3)]
                if k%2:
                    y = [[rng.randrange(n) for _ in range(m)] for m in lengths]
                    add('random', deck, j, d, y)
                else:
                    letters, tags = rng.choice(groups)
                    q = (n-1)//3
                    x = [[rng.randrange(q) for _ in range(m)] for m in lengths]
                    profiles = [(rng.randrange(2),rng.randrange(3),rng.randrange(3)) for _ in range(q)]
                    g = [rng.randrange(3) for _ in deck]
                    book = letters, tags, profiles
                    y, cards = encode(n, rng, x, book, deck, j, d, g)
                    verify(book, event_list(y, cards, j), d, (deck, y, cards, j), g)
                    add('planted', deck, j, d, y, cards)
        answers = exact(n, cases)
        counts, stats, examples = Counter(), Counter(), []
        for i, (events, d, packet, kind) in enumerate(cases):
            decision = pair(events, d, n, 5, packet=packet)
            truth = 'FEASIBLE' if answers[i] else 'EMPTY'
            assert decision['status'] == truth, (i, decision, truth, packet)
            if kind in ('clash','planted','distinct'):
                assert bool(answers[i]) == (kind != 'clash')
            counts[kind+'_'+truth] += 1
            if kind in ('clash','distinct'):
                examples.append([kind, packet[-1], events, answers[i], decision['explicit']['sample']])
            for key in ('closed','leaves','failed_groupings','group_nodes'):
                stats[key] += decision['explicit'].get(key, 0)
        receipt[n] = dict(packets=len(cases), counts=counts, per_walk=stats, examples=examples,
                          books=len(groups), cpu=cpu()-start)
        print(n, receipt[n], flush=True)
    write('tiny.json', receipt)


def english():
    text = unicodedata.normalize('NFC', controls.BOOKS['EN'].read_text().upper())
    return {'EN':' '.join(''.join(c if c in controls.EN else ' ' for c in text).split())}


def planted(i, books, bases):
    cell = CELLS[i//3]
    deck_id, frame, j, stop_id, stop, fn = cell
    seed = 792000+i
    rng = Random(seed)
    x, offsets, _ = controls.draw(books, rng, frame, 3, 'EN')
    d = W.stream(stop, fn, max(map(len, x)))
    deck = frames.initial(bases[deck_id], frame)
    G = [rng.randrange(3)]*83 if i%3==0 else [rng.randrange(3) for _ in range(83)]
    L = [rng.randrange(2) for _ in range(27)]
    H = [rng.randrange(3) for _ in range(54)]
    profiles = list(zip(L,H[:27],H[27:]))
    spare = (26,rng.randrange(3))  # space
    table = list(itertools.product(range(27), range(3)))+[spare]
    rng.shuffle(table)
    book = [k for k,t in table], [t for k,t in table], profiles
    y, cards = encode(82, rng, x, book, deck, j, d, G)
    copies = [sum(z.count(a) for z in y) for a, pair0 in enumerate(table) if pair0==spare]
    assert len(copies)==2 and min(copies)>0
    controls.roundtrip(bases[deck_id], frame, 1, y, table, x)
    packet = deck, y, cards, j
    ev = event_list(y, cards, j)
    pred = verify(book, ev, d, packet, G)
    used = Counter(G[e[-1]] for e in ev)
    assert len(used)==(1 if i%3==0 else 3)
    info = dict(seed=seed, cell=label(cell), cases=sum(map(len,x)), offsets=offsets,
                spare=copies, G_counts=used, pred=pred)
    return info, packet, ev, d, book


def matched(i, bases, seed=792500):
    cell = CELLS[i]
    deck_id, frame, j, stop_id, stop, fn = cell
    deck = frames.initial(bases[deck_id], frame)
    rng = Random(seed+i)
    skip = 2 if frame=='F2' else 0
    y = []
    # Match the entire opening tree, including exact split points.
    for pos, length in enumerate(frames.LENGTHS):
        row = [rng.randrange(82) for _ in range(length-skip)]
        if pos:
            k, ref = max((frames.opening(pos,l)-skip,l) for l in range(pos))
            row[:k] = y[ref][:k]
            forbidden = {z[k] for z in y if z[:k] == row[:k]}
            while row[k] in forbidden:
                row[k] = rng.randrange(82)
        y.append(row)
    cards = [physical(deck, z) for z in y]
    frames.check_openings(y, skip)
    frames.check_openings(cards, skip)
    assert all(frames.inverse(deck, row, 1) == (z,None) for z,row in zip(y,cards))
    d = W.stream(stop,fn,max(map(len,y)))
    return (deck,y,cards,j), event_list(y,cards,j), d


def controls_run():
    books, bases = english(), frames.decks()
    results = []
    start = cpu()
    for i in range(36):
        info, packet, ev, d, book = planted(i, books, bases)
        res = pair(ev, d, 82, 10, packet=packet, supplied=book)
        assert res['status'] == 'FEASIBLE', (info,res)
        info['true_branch'] = res
        print(i, info['cell'], 'supplied selector', res['status'],res['explicit']['max_dim'],
              res['explicit']['group_nodes'], flush=True)
        results.append(info)
    write('practice.json',dict(cpu=cpu()-start, plants=results))


def nulls():
    books, bases = english(), frames.decks()
    results = []
    used = {exe:0 for exe in EXES}
    start = cpu()
    for i in range(48):
        if i < 36:
            info, packet, ev, d, _ = planted(i, books, bases)
            fn = 'RF'.replace(CELLS[i//3][-1],'')
            d = W.stream(CELLS[i//3][-2], fn, len(d))
            name, seed, kind = info['cell'], info['seed'], 'wrong'
        else:
            packet, ev, d = matched(i-36, bases)
            name, seed, kind = label(CELLS[i-36]), 792500+i-36, 'matched'
        seconds = (590-max(used.values()))/(48-i)
        res = pair(ev, d, 82, seconds, packet=packet)
        for exe in EXES:
            used[exe] += res[exe]['total_cpu']
        print(i, name, kind, res['status'],res['explicit']['nodes'], used, flush=True)
        results.append(dict(cell=name,seed=seed,kind=kind,**res))
    write('nulls.json',dict(cpu=cpu()-start, per_walk=used, cases=results))


if __name__ == '__main__':
    for action in sys.argv[1:]:
        {'tiny':tiny, 'true':controls_run, 'nulls':nulls}[action]()
