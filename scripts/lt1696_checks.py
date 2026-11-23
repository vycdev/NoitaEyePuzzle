"""Compare the shortened-prefix arms and widening cores with literal toy keys."""

from dataclasses import replace
from random import Random

from pysat.solvers import Cadical300

from cg1689_sat import LEVELS, active_gates, cut_gates, next_cutoffs
from cl1466_engine import LayoutCase
from ds1484_checks import banks, signature
from fm1577_common import encrypt
from fm1577_encoding import opening_root
from lt1696_core import active_core
from sn1674_replay import Replay
from sp1665_checks import literal, packet
from sp1665_search import extract, model_values, prefix_case, stock
from ss1686_checks import enumerate_arm
from ss1686_worker import check_prefix, reject_suffix

SEED = 1696001


def small_cases():
    rng = Random(SEED)
    for i in range(8):
        n, a = (6, 2) if i % 2 == 0 else (7, 3)
        sites = [n * x // a for x in range(a)]
        menu = banks(n, tuple(sites))
        perms = [list(rng.choice(choices)) for choices in menu]
        q = rng.sample(range(n), n)
        for _ in range(1500):
            cuts = [rng.randrange(2, 6) for _ in range(3)]
            text = [[rng.randrange(a) for _ in range(cut + 3)] for cut in cuts]
            cipher = encrypt(text, q, perms, sites)
            covered = {g for body, cut in zip(cipher, cuts, strict=True) for g in body[:cut]}
            if len(covered) == n:
                break
        else:
            raise AssertionError("Tiny prefix never observed all glyphs")
        crib = [body[:cut] + [None] * 3 for body, cut in zip(text, cuts, strict=True)]
        fixed = {site: q[site] for site in rng.sample(range(n), n - 3)}
        case = LayoutCase(n, a, fixed, {0: perms[0]}, cipher, crib, "", "", sites)
        if i % 4 == 2:
            altered = [body[:] for body in cipher]
            altered[0][-1] = (altered[0][-1] + 1) % n
            case = replace(case, ciphertext=altered)
        rankings = []
        for choices, planted in zip(menu, perms, strict=True):
            rows = [list(move) for move in rng.sample(choices, len(choices))]
            rows.remove(planted)
            rows.insert(min(i % 4 * 3, len(rows)), planted)
            rankings.append(rows)
        yield case, rankings, cuts


def core_audit(case, crop, root, rankings, legal):
    data = packet(case)
    traced = Replay(data)
    found, cores, invalid = {}, [], 0
    cutoffs = [LEVELS[0]] * case.a
    with Cadical300() as solver:
        pool, _ = stock(solver, crop, root)
        assert pool.names is not None
        gates = cut_gates(pool, rankings)
        values = model_values(solver)
        while True:
            active = active_gates(gates, cutoffs)
            if solver.solve(assumptions=list(active)):
                key, pushes, text = extract(pool, data, values)
                check_prefix(pool, key)
                sig = signature(key["q"], key["T"])
                assert all(m is None or row in entries[:m] for row, entries, m in
                           zip(key["T"], rankings, cutoffs, strict=True))
                if text is not None:
                    assert sig not in found
                    found[sig] = tuple(map(tuple, text))
                    pool.block(key, pushes)
                else:
                    reject_suffix(pool, traced, key, pushes, values)
                    invalid += 1
                continue
            core = active_core(solver, active)
            unseen = set(legal) - set(found)
            assert all(any(list(sig[1][r]) not in rankings[r][:cutoffs[r]] for r in core)
                       for sig in unseen)
            if not core:
                break
            wider = next_cutoffs(cutoffs, core)
            assert [r for r in range(case.a) if wider[r] != cutoffs[r]] == core
            cores.append(dict(rows=core, before=cutoffs, after=wider, remaining_legal=len(unseen)))
            cutoffs = wider
    assert found == legal
    return dict(legal_keys=len(found), rejected_suffixes=invalid, failed_cores=cores)


def check(mode):
    rows = []
    for index, (case, rankings, cuts) in enumerate(small_cases()):
        crop = prefix_case(case)
        root = opening_root(crop, "L1249")
        oracle, tested = literal(case, crop)
        assert oracle
        legal = {sig: text for sig, text in oracle.items() if text is not None}
        result = dict(case=index, cards=case.n, cuts=cuts, literal_keys=tested,
                      prefix_keys=len(oracle), full_keys=len(legal))
        if mode == "tiny-core":
            result.update(core_audit(case, crop, root, rankings, legal))
        else:
            guesses = [rows[0] for rows in rankings]
            for radius in (0, 1, 6):
                expected = {sig: text for sig, text in oracle.items() if sum(
                    list(row) != guess for row, guess in zip(sig[1], guesses, strict=True)) <= radius}
                assert enumerate_arm(case, crop, root, guesses, radius, True)[0] == expected
                assert enumerate_arm(case, crop, root, guesses, radius)[0] == {
                    sig: text for sig, text in expected.items() if text is not None}
            for pinned in ((1,), tuple(range(1, case.a))):
                expected = {sig: value for sig, value in legal.items()
                            if all(list(sig[1][r]) == guesses[r] for r in pinned)}
                assert enumerate_arm(case, crop, root, guesses, pinned)[0] == expected
        rows.append(result)
    if mode == "tiny-core":
        assert sum(len(row["failed_cores"]) for row in rows) > 0
        assert sum(row["rejected_suffixes"] for row in rows) > 0
    return dict(status="PASS", seed=SEED, literal_keys=sum(row["literal_keys"] for row in rows), cases=rows)
