"""Failed-literal census for moves in the known Noita practice prefixes."""
from dataclasses import replace
from hashlib import sha256
from itertools import combinations
import json
from math import log2, prod
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from cl1466_checks import toy_root
from cs1464_engine import opening_length
from ds1484_checks import banks, brute, signature
from ds1484_packets import encrypt, legal_row, replay
from mc1533_assume import eager, literals, stock
from sc1409_replay_io import Case, parse, read, write
from sc1409_replay_sat import FALSE, TRUE


def prefix(case):
    lengths = [opening_length(crib) for crib in case.crib]
    assert all(lengths)
    return replace(case,
                   crib=[row[:n] for row, n in zip(case.crib, lengths, strict=True)],
                   ciphertext=[row[:n] for row, n in zip(case.ciphertext, lengths, strict=True)])


def build(solver, case, root):
    solver.configure({"seed": stock.SEED})
    encoding = eager.build(solver, case, root, "E+P")
    solver.set_phases(encoding.formula.phases)
    return encoding


def rows_for(case, letter):
    """Enumerate the legal post-advance pull permutations without scanning n!."""
    identity = list(range(case.n))

    def row(pairs):
        moved = identity.copy()
        for new, old in pairs:
            moved[new] = old
        return tuple(moved)

    yield tuple(identity)
    if letter in case.moves:
        return
    for a, b, c in combinations(identity, 3):
        yield row(((a, b), (b, c), (c, a)))
        yield row(((a, c), (b, a), (c, b)))
    for a, b, c, d in combinations(identity, 4):
        for left, right, other in ((b, c, d), (c, b, d), (d, b, c)):
            yield row(((a, left), (left, a), (right, other), (other, right)))


def allowed_rows(case, letter, domain, surviving):
    named = case.moves.get(letter)
    menu = [tuple(named)] if named is not None else rows_for(case, letter)
    baseline = root_count = 0
    legal, used = [], set()
    for row in menu:
        if not legal_row(row, letter, case.readers, case.n):
            continue
        baseline += 1
        bits = tuple(1 << ((old + 1) % case.n) for old in row)
        if all(mask & bit for mask, bit in zip(domain, bits, strict=True)):
            root_count += 1
            if all(mask & bit for mask, bit in zip(surviving, bits, strict=True)):
                legal.append(row)
                used.update((new, (old + 1) % case.n) for new, old in enumerate(row))
    assert len(legal) == len(set(legal))
    return sorted(legal), baseline, root_count, len(used)


def masks(pairs, n):
    result = [0] * n
    for new, old in pairs:
        result[new] |= 1 << old
    return result


def probe(solver, encoding, letters):
    """Only commit negative units justified by conflict under one positive arc."""
    case = encoding.case
    assert solver.propagate()[0]
    all_arcs = {x: {(new, old): encoding.moves[x].inverse[new].get(old, FALSE)
                    for new in range(case.n) for old in range(case.n)}
                for x in letters}
    live = {x: {arc: lit for arc, lit in arcs.items() if lit != FALSE}
            for x, arcs in all_arcs.items()}
    probes = {x: 0 for x in letters}
    sweeps = 0
    while True:
        changed = False
        sweeps += 1
        for letter in letters:
            for arc, literal in list(live[letter].items()):
                if literal == TRUE:
                    continue
                probes[letter] += 1
                if not solver.propagate(assumptions=[literal])[0]:
                    solver.add_clause([-literal])
                    del live[letter][arc]
                    changed = True
        if not changed:
            break
    assert solver.propagate()[0]
    results = {}
    for letter in letters:
        domain = masks((arc for arc, lit in all_arcs[letter].items() if lit != FALSE), case.n)
        surviving = masks(live[letter], case.n)
        rows, baseline, root_count, used = allowed_rows(case, letter, domain, surviving)
        assert rows and baseline >= root_count >= len(rows)
        results[letter] = dict(domain_masks=domain, arc_masks=surviving,
                               native_arcs=sum(x.bit_count() for x in domain),
                               surviving_arcs=len(live[letter]), arcs_used_by_rows=used,
                               failed_arcs=sum(x.bit_count() for x in domain) - len(live[letter]),
                               probes=probes[letter], law_rows=baseline, native_rows=root_count,
                               legal_rows=len(rows), log2=log2(len(rows)), rows=rows)
    return results, sweeps


def check(packet, root_path, answer, null):
    case, root, key = parse(packet), read(root_path), read(answer)
    full = eager.build(stock.CountOnly(), case, root, "E+P")
    p = prefix(case)
    key = key | {"plaintext": p.crib} if null else key
    assert len(replay(p.packet() if null else case.packet(), key)) == (391 if null else 1027)
    with Cadical300() as solver:
        enc = build(solver, p, root)
        pins = literals(enc, list(enumerate(key["T"])))
        assert FALSE not in pins and solver.propagate(assumptions=pins)[0]
    return dict(status="PASS", full_cnf=full.formula.counts(),
                phases=sha256(json.dumps(full.formula.phases, separators=(",", ":")).encode()).hexdigest(),
                planted_arcs=case.a * case.n, full_replay=not null, matched_parent_prefix_replay=null)


def toys():
    seed = 1536007
    rng = Random(seed)
    cases = []
    for trial in range(10):
        n, a = 7, 2 + (trial % 2)
        slots = list(range(n))
        readers = tuple(n * x // a for x in range(a))
        bank = banks(n, readers)
        q = rng.sample(slots, n)
        moves = [list(rng.choice(options)) for options in bank]
        plaintext = [[rng.randrange(a) for _ in range(length)] for length in (4 + trial, 5 + trial)]
        names = {slot: q[slot] for slot in rng.sample(slots, n - 2)}
        case = Case(n, a, names, {0: slots}, encrypt(plaintext, q, moves, readers), plaintext, "-", "-")
        exact = brute(case)
        assert signature(q, moves) in exact
        with Cadical300() as solver:
            enc = build(solver, case, toy_root(case))
            results, sweeps = probe(solver, enc, range(a))
        for x, result in results.items():
            exact_rows = {rows[x] for _, rows in exact}
            assert result["law_rows"] == len(bank[x])
            assert exact_rows <= set(result["rows"])
            cases.append(dict(trial=trial, letter=x, exact=len(exact_rows),
                              retained=result["legal_rows"], sweeps=sweeps,
                              pruned_arcs=result["failed_arcs"], exact_keys=len(exact)))
    return dict(status="PASS", seed=seed, toys=10, comparisons=cases)


def census(packet, root_path, letters):
    case, root = prefix(parse(packet)), read(root_path)
    with Cadical300() as solver:
        encoding = build(solver, case, root)
        results, sweeps = probe(solver, encoding, letters)
    return dict(status="COMPLETE", sweeps=sweeps, letters=letters,
                product=prod(row["legal_rows"] for row in results.values()),
                prefix_cnf=encoding.formula.counts(), rows=results)


if __name__ == "__main__":
    mode, target, *args = sys.argv[1:]
    if mode == "toys":
        result = toys()
    elif mode == "check":
        result = check(*args[:3], bool(int(args[3])))
    else:
        assert mode == "census"
        result = census(*args[:2], list(map(int, args[2:])))
    write(Path(target), result)
