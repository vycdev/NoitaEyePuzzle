"""W672 follow-up A, exact path existence in fixed short-alphabet banks."""
import collections
import itertools
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

import magician_procedures_20261024 as magic
import deck_model as toy
from literal import (I, PM, HEAD, C0, NAMES, S, EN, bank, inv, oracle_encode,
                     data, save, digest, GEN, ROOT)
from replay import draws, shuffle

D = PM().shuffle()
P = inv(D)
CAP = 100000


def key():
    r = PM()
    assert r.shuffle() == D
    return r


def recipes():
    books, aliases, _, count = magic.material()
    assert len(books) == 2359 and len(aliases) == count
    for b in books:
        yield "magic", b["id"], b["chars"], b["qs"], None
    toy_ops = toy.actions()
    cipher = toy.encrypt(EN.replace(" ", ""), toy_ops, D)
    assert toy.decrypt(cipher, toy_ops, D) == EN.replace(" ", "")
    yield "toy", "831026", HEAD[:26], toy_ops, None
    for an, chars in magic.ALPHABETS.items():
        n = len(chars)
        for op in ("site", "pos", "gak"):
            b = bank(op, key())
            if op == "gak":
                qs = []
                for i in range(1, n+1):
                    q = b[:]
                    j = q.index(i)
                    q[j], q[0] = q[0], q[j]
                    qs.append(q)
            else:
                qs = b[1:n+1]
            yield op, an, chars, qs, None
        r = key()
        yield "independent", an, chars, [r.shuffle() for _ in chars], None
        cuts = key().shuffle()[:n]
        yield "faro", an, chars, [magic.operation(I, "conjugate:in42", c) for c in cuts], None
        r = key()
        classes = [r.shuffle() for _ in range(3)]
        sites = r.shuffle()[:n]
        green, blue = "MGICRTK", "ABDEFHJLNOPQ"
        parts = [
            [j % 3 for j in range(n)], [j // (n//3) for j in range(n)],
            [0 if c in green else 1 if c in blue else 2 for c in chars],
            [0 if c in green else 1 if c in blue[:-1] else 2 for c in chars],
            [r.draw(2) for _ in chars]]
        for k, ids in enumerate(parts):
            yield "class"+str(k), an, chars, [classes[i] for i in ids], sites


def compile_actions(rows, sites):
    table = defaultdict(dict)
    for i, (q, r) in enumerate(zip(rows, sites)):
        assert sorted(q) == I
        action = bytes(q)
        if action not in table[r]:
            table[r][action] = bytes(inv(q)) + bytes(range(83, 256))
    return {r: tuple(group.values()) for r, group in table.items()}


def possible(positions, wire, table, before):
    """Inverse-deck propagation. Dedup identical decks, not just emitted sites."""
    if before and positions[wire[0]] != 0:
        return 0, 0
    frontier = {positions}
    n = 0
    for j in range(int(before), len(wire)):
        n += len(frontier)
        if n > CAP:
            return -1, n
        card = wire[j]
        frontier = {p.translate(move) for p in frontier for move in table.get(p[card], ())}
        if not frontier:
            return j, n
    return len(wire), n


def physical(cards, wire, rows, sites, before):
    if before and cards[0] != wire[0]:
        return 0
    frontier = {cards}
    n = 0
    for j in range(int(before), len(wire)):
        n += len(frontier)
        if n > CAP:
            return -1
        nxt = set()
        for d in frontier:
            for i, a in enumerate(sites):
                if d[a] == wire[j]:
                    nxt.add(bytes(d[k] for k in rows[i]))
        if not nxt:
            return j
        frontier = nxt
    return len(wire)


def all_solutions(cards, wire, rows, sites, before, chars):
    # This branch is reached only for fully compatible observations.
    def visit(d, t, text):
        if t == len(wire):
            for tail in (chars if before else [""]):
                yield text+tail
            return
        for c, a, q in zip(chars, sites, rows):
            if d[a] == wire[t]:
                yield from visit([d[i] for i in q], t+1, text+c)
    for text in visit(cards, int(before), ""):
        assert forward(cards, text, rows, sites, before, chars) == list(wire)
        yield text


def forward(cards, text, rows, sites, before, chars):
    d = list(cards)
    out = []
    for c in text:
        i = chars.index(c)
        out.append(d[0] if before else d[sites[i]])
        d = [d[v] for v in rows[i]]
    return out


def controls(books):
    tests = Counter()
    for family, _, alphabet, rows, readers in books:
        sites = readers or [q[0] for q in rows]
        lookup = compile_actions(rows, sites)
        if family.startswith("class"):
            # Separate expression for the generator, then original oracle.
            nxt = draws(S, 82)
            cls = [shuffle(nxt, I) for _ in range(3)]
            loc = shuffle(nxt, I)
            assert loc[:len(alphabet)] == sites
            if family.endswith("4"):
                assert [cls[nxt(3)] for c in alphabet] == rows
        for before in ((False, True) if readers is None else (False,)):
            length = 4
            text = (alphabet[1] + alphabet[-1] + "AT")[:length]
            wire = forward(D, text, rows, sites, before, alphabet)
            if not before:
                indexes = [alphabet.index(c) for c in text]
                if readers is None:
                    original = dict(deck=D, fam=0, qs=rows)
                else:
                    original = dict(deck=D, fam=1, shuffles=rows, read=sites,
                                    classes=list(range(len(alphabet))))
                assert oracle_encode(original, indexes) == wire
            assert possible(bytes(P), wire, lookup, before)[0] == length
            assert physical(bytes(D), wire, rows, sites, before) == length
            wire[0] = next(v for v in I if P[v] not in ([0] if before else sites))
            assert possible(bytes(P), wire, lookup, before)[0] == 0
            assert physical(bytes(D), wire, rows, sites, before) == 0
            tests[family] += 1
    return dict(tests)


def inputs(wires):
    frames = {}
    for kind in ("base", "swap", "cut", "P", "D"):
        for start in (1, 2, 16):
            cases = []
            for m, raw in enumerate(wires):
                d = D[:]
                i = 74+m
                assert d[i] == raw[0]
                if kind == "swap":
                    d[i], d[0] = d[0], d[i]
                if kind == "cut":
                    d = d[i:] + d[:i]
                trans = {"P": P, "D": D}.get(kind, I)
                line = bytes(trans[v] for v in raw[start:])
                cases.append((bytes(d), bytes(inv(d)), line))
            frames[kind, start] = cases
    return frames


def main():
    then = perf_counter()
    books = list(recipes())
    planted = controls(books)
    print("planted and corrupted", sum(planted.values()), flush=True)
    frames = inputs(data())
    hist = defaultdict(Counter)
    totals = Counter()
    deepest = {}
    tested = peak = 0
    complete = []
    path = GEN/"depths.tsv"
    GEN.mkdir(exist_ok=True, parents=True)
    with path.open("w") as f:
        print("family", "bank", "timing", "initial", "start", *NAMES, sep="\t", file=f)
        for family, code, alphabet, rows, readers in books:
            sites = readers or [q[0] for q in rows]
            lookup = compile_actions(rows, sites)
            for before in ((False, True) if readers is None else (False,)):
                for (kind, start), cases in frames.items():
                    if kind in ("P", "D") and family not in ("gak", "pos", "site", "independent"):
                        continue
                    header = [family, code, "before" if before else "after/site", kind, start]
                    depths = []
                    for m, (deck, p, wire) in enumerate(cases):
                        depth, nodes = possible(p, wire, lookup, before)
                        assert physical(deck, wire, rows, sites, before) == depth
                        peak = max(peak, nodes)
                        tested += nodes
                        depths.append(depth)
                        hist[family][depth] += 1
                        if depth > deepest.get(family, [-1])[0]:
                            deepest[family] = [depth, header, NAMES[m]]
                        if depth == len(wire):
                            for text in all_solutions(deck, wire, rows, sites, before, alphabet):
                                complete.append((header, NAMES[m], text))
                                print("complete", complete[-1], flush=True)
                    print(*header, *depths, sep="\t", file=f)
                    totals[family] += 1
    n = sum(totals.values())
    result = dict(settings=n, panels=n*9, completed_paths=len(complete), outputs=complete,
                  capped=sum(b[-1] for b in hist.values()), peak=peak, states=tested,
                  settings_by_family=totals, maxima=deepest, histograms=hist,
                  plants_and_corruptions=planted, file=digest(path),
                  seconds=round(perf_counter()-then, 5))
    save("banks.json", result)
    print(n, tested, peak, result["seconds"], result["capped"], len(complete))
    print(totals, deepest)


if __name__ == "__main__":
    main()
