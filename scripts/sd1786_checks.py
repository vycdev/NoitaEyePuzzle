"""Planted-row and archived-menu audits for synthetic L1249 practice decks."""
from collections import Counter
from random import Random

from ft1578_runtime import read, write
from sd1786_rule import ASSETS, WORK, certify, legal, observations, ranks, root_export, shape


def trial(seed, shifted, *, double=False):
    from fm1577_common import encrypt
    from nj1606_common import LENGTHS, mask
    from s83_1749_inputs import cuts

    rng = Random(seed)
    n, a = 83, 27
    readers = [n*x//a for x in range(a)]
    if shifted:
        readers = [3*x + rng.randrange(2) for x in range(a)]
        assert all(y-x >= 2 for x, y in zip(readers, readers[1:])) and readers[-1] < n-1
        assert readers != [n*x//a for x in range(a)]
    rows = [list(range(n)) for _ in range(a)]
    # Deliberately create reader-to-reader arcs in every nonzero row.
    for x in range(1, a):
        origin = (readers[x] - 1) % n
        target = rng.choice(readers)
        remaining = rng.sample([i for i in range(n) if i not in (origin, target)], 3)
        if x % 3 == 1:
            third = remaining[0]
            rows[x][target], rows[x][third], rows[x][origin] = origin, target, third
        elif x % 3 == 2:
            u, v = remaining[:2]
            rows[x][target], rows[x][origin], rows[x][u], rows[x][v] = origin, target, v, u
    q = rng.sample(range(n), n)
    repeat = [next((y for y, site in enumerate(readers) if (row[site]+1) % n == readers[x]), None)
              for x, row in enumerate(rows)]
    text = []
    for m, length in enumerate(LENGTHS):
        line = [1 if double and m == 0 else rng.randrange(a)]
        for i in range(1, length):
            banned = repeat[line[-1]]
            if double and m == 0 and i == 1:
                assert banned is not None
                line.append(banned)
            else:
                line.append(rng.choice([y for y in range(a) if y != banned]))
        text.append(line)
    packet = dict(n=n, a=a, sites=readers, names=[], moves=[[0, rows[0]]], crib=text,
                  ciphertext=encrypt(text, q, rows, readers), lm="-", source_model="-")
    return mask(packet, cuts(720)), dict(q=q, T=rows, plaintext=text)


def sat_witness(packet, root, key, free):
    from cl1466_engine import load_case
    from cg1426_pool import MeteredFormula
    from pysat.solvers import Cadical300
    from sd1786_symbolic import install_sound
    from wt1694_solver import stock
    import sy1785_symbolic as symbolic

    case = load_case(packet)
    with install_sound(case), Cadical300() as solver:
        menus = [[row] for row in key["T"]]
        root, admitted = symbolic.constrain_menus(case, root, menus, free, False)
        assert root is not None
        pool = symbolic.SymbolicPool(MeteredFormula(solver), case, root, free)
        symbolic.add_menus(pool, admitted)
        pool.prepare("B")
        for crib, path in zip(case.crib, pool.paths, strict=True):
            pool.extend(path, min(len(crib), len(crib) - crib.count(None) + 2))
        given = stock.assumptions(pool, key)
        assert -1 not in given and solver.solve(assumptions=given)
        model = set(solver.get_model())
        found, pushes = pool.candidate(model)
        text, failures = pool.trace(found, pushes, model)
        assert not failures and found == {field: key[field] for field in ("q", "T")} and text == key["plaintext"]
        return dict(certify(read(packet), found | {"plaintext": text}, "sound"),
                    adjacent_clauses=pool.topology["adjacent_clauses"], symbolic_rows=sorted(free),
                    formula=pool.formula.counts())


def run(output):
    import numpy as np
    from ch1704_inputs import audit_domains
    from cl1466_engine import load_case
    from ds1484_packets import legal_row as old_legal

    controls = []
    packet_path, root_path = (WORK / "workers" / f"sound-check.{kind}.json" for kind in ("packet", "root"))
    complete = []
    for index in range(41):
        seed = 17860000 + index
        packet, key = trial(seed, 30 <= index < 40, double=index == 40)
        assert sum(x is not None for line in packet["crib"] for x in line) == 720
        assert sum(a == b for line in packet["ciphertext"] for a, b in zip(line, line[1:])) == (index == 40)
        pairs = observations(packet["crib"], packet["ciphertext"], packet["a"])
        n, readers, rows = packet["n"], packet["sites"], key["T"]
        assert all(legal(row, x, readers, n, pairs) for x, row in enumerate(rows))
        # Strong positive native test. Every legal reference is rank one under
        # weights favoring precisely its arcs, even if the old rule rejects it.
        weights = np.full((packet["a"], n, n), .1)
        for x, row in enumerate(rows):
            weights[x, np.arange(n), row] = .9
        menus, counts, _ = ranks(ASSETS / "sound-rank.dylib", packet, weights, "sound", limit=1)
        assert all(count > 0 for count in counts) and [menu[0] for menu in menus] == rows
        write(packet_path, packet)
        root_export(packet_path, root_path)
        masks = audit_domains(load_case(packet_path), read(root_path), key)
        controls.append(dict(seed=seed, nonadjacent_shifted=30 <= index < 40, observed_double=index == 40,
                             rows_retained=len(rows), root_masks=masks,
                             legacy_rejected=sum(not old_legal(row, x, readers, n) for x, row in enumerate(rows))))
        if index in {0, 30, 40}:
            complete.append(sat_witness(packet_path, read(root_path), key, {1, 2, 4}))
        print("checks", index + 1, flush=True)
    assert all(row["adjacent_clauses"] for row in complete)
    write(output, dict(status="PASS", controls=controls, known_key=complete))


def audit(packet, root, proposal, soft, truth, output):
    import numpy as np
    from ds1484_packets import legal_row as old_legal

    data, saved, planted = read(packet), read(proposal), read(truth)
    physical = certify(data, planted, "sound")
    readers, n, a = (data[k] for k in ("sites", "n", "a"))
    used = {x for body in planted["plaintext"] for x in body[:-1]}
    pairs = observations(data["crib"], data["ciphertext"], a)
    rows, masks = planted["T"], read(root)["root_domains"]
    library = ASSETS / "sound-rank.dylib"
    with np.load(soft, allow_pickle=False) as payload:
        weights = payload["moves"]
        reranked, _, native_old = ranks(library, data, weights, "old", reference=rows)
        _, _, native_sound = ranks(library, data, weights, "sound", reference=rows)
    details = []
    for x, (row, menu) in enumerate(zip(rows, saved["rankings"], strict=True)):
        if x not in used:
            continue
        saved_rank = menu.index(row) + 1 if row in menu else None
        conflict_sites = [site for site, old in enumerate(row)
                          if not masks[x*n+site] & (1 << ((old + 1) % n))]
        old_ok = old_legal(row, x, readers, n)
        if saved_rank == 1 and not conflict_sites:
            continue
        ref = native_old[x]
        assert (ref is None) == (not old_ok)
        if ref and ref <= len(reranked[x]):
            assert reranked[x][ref-1] == row
        if not shape(row, x, n):
            reason = "another_filter"
        elif not old_ok:
            reason = "blanket_double"
        elif conflict_sites:
            reason = "another_filter"
        else:
            reason = "ranked_out"
        details.append(dict(row=x, saved_rank=saved_rank, reason=reason,
                            legacy_native_rank=ref, sound_native_rank=native_sound[x],
                            admissible_by_observed_pairs=legal(row, x, readers, n, pairs),
                            root_conflict_sites=conflict_sites))
    counts = Counter(row["reason"] for row in details)
    write(output, dict(status="PASS", used_rows=len(used), physical=physical,
                       counts={k: counts[k] for k in ("blanket_double", "another_filter", "ranked_out")},
                       absent=sum(row["saved_rank"] is None for row in details),
                       below_first=sum(row["saved_rank"] is not None for row in details),
                       rows=details))


def walk_control(output):
    """Verify the second encoding with missing moves and independently replay it."""
    from cl1466_engine import load_case
    from sd1786_symbolic import install_sound
    from sd1786_walk import try_walk

    packet, truth = trial(17869900, False, double=True)
    packet["names"] = list(enumerate(truth["q"]))
    path = WORK / "packets" / "walk-control.packet.json"
    root_path = WORK / "packets" / "walk-control.root.json"
    write(path, packet)
    root_export(path, root_path)
    case, root = load_case(path), read(root_path)
    free = frozenset({1})
    guess = dict(q=truth["q"][1:] + truth["q"][:1],
                 T=[list(range(case.n)) if x in free else row for x, row in enumerate(truth["T"])])
    with install_sound(case):
        # Row 1 has a known successor that truly repeats its glyph, so the
        # default move is not admissible. The intended unknown rows still must
        # be recovered by the native branching code.
        key, status, counts = try_walk(case, root, guess, free, "sound", 30)
    if status != "LEGAL_KEY":
        return write(output, dict(status=status, counts=counts))
    physical = certify(packet, key, "sound")
    assert key["plaintext"] == truth["plaintext"]
    write(output, dict(status="PASS", replay=physical,
                       exact_moves=key["T"] == truth["T"], counts=counts, reset_supplied=True))
