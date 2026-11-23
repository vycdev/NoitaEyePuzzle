"""Compare move-only replay clauses against exhaustive synthetic deck enumeration."""

from itertools import permutations, product
from random import Random

from pysat.solvers import Cadical300

from cl1466_engine import LayoutCase, load_case
from ds1484_checks import signature
from fm1577_common import decrypt, encrypt, legal
from fm1577_encoding import assumptions, opening_root
from fm1577_worker import limit_reads
from ft1578_runtime import read, verify
from nj1606_common import replay
from sc1409_replay_sat import FALSE
from sn1674_preflight import MANIFEST, OUT, ROOT, begin, checkpoint, configure
from sn1674_replay import Profile, Replay, unused_row_completions
from sp1665_checks import literal_read, packet
from sp1665_search import Partition, extract, model_values, prefix_case, stock


def pushed(rows, n):
    return [tuple(row.index((old - 1) % n) for old in range(n)) for row in rows]


def enumerate_literal(case, crop, banks):
    seen = {}
    slots = [site for site in range(case.n) if site not in case.names]
    glyphs = sorted(set(range(case.n)) - set(case.names.values()))
    choices = [[case.moves[x]] if x in case.moves else rows for x, rows in enumerate(banks)]
    checked = 0
    for remaining, rows in product(permutations(glyphs), product(*choices)):
        reset = case.names | dict(zip(slots, remaining, strict=True))
        q = [reset[slot] for slot in range(case.n)]
        checked += 1
        if literal_read(crop.ciphertext, q, rows, case.readers, crop.crib) is not None:
            seen[signature(q, rows)] = literal_read(case.ciphertext, q, rows, case.readers, case.crib)
    return seen, checked


def check_case(case, policy, banks):
    data = packet(case)
    crop = prefix_case(case)
    oracle, checked = enumerate_literal(case, crop, banks)
    assert oracle
    expected = {k: v for k, v in oracle.items() if v is not None}
    root = opening_root(crop, "L1249")
    traced = Replay(data)
    pushed_keys = {key: pushed(key[1], case.n) for key in oracle}
    for key, text in oracle.items():
        decoded, failure = traced.decode(key[1], pushed_keys[key])
        assert (tuple(map(tuple, decoded)) if decoded is not None else None) == text
        assert (failure is None) == (text is not None)
    unused = unused_row_completions(crop, root)
    for x, count in unused.items():
        masks = root["root_domains"][x*case.n:(x+1)*case.n]
        assert count == sum(all(mask & (1 << ((source + 1) % case.n))
                                for mask, source in zip(masks, row, strict=True)) for row in banks[x])

    with Cadical300() as solver:
        pool, types = stock(solver, crop, root)
        values = model_values(solver)
        split = Partition(solver, pool, types, policy, lambda: None)
        profile = Profile(pool, unused)
        remaining = set(oracle)
        actual = {}
        removed_counts = []
        width_values = []

        def accept(_piece):
            key, pushes, text = extract(pool, data, values)
            sig = signature(key["q"], key["T"])
            assert sig in remaining
            answer = tuple(map(tuple, text)) if text is not None else None
            assert answer == oracle[sig]
            if text is not None:
                actual[sig] = answer
                remaining.remove(sig)
                pool.block(key, pushes)  # Enumerate every legal key in this control.
                return False
            _, failure = traced.decode(key["T"], pushes)
            literals = failure.literals(pool)
            assert all(lit in values for lit in literals)
            excluded = {other for other, other_push in pushed_keys.items()
                        if all(other_push[x][old] == new for x, old, new in failure.cells)}
            assert excluded.isdisjoint(expected)
            newly = excluded & remaining
            assert sig in newly
            receipt = profile.record(failure, literals)
            assert len(newly) >= receipt["keys_removed_lower_bound"]
            removed_counts.append(len(newly))
            width_values.append(len(receipt["move_cells"]))
            remaining.difference_update(newly)
            pool.formula.add(*(-lit for lit in sorted(literals) if lit > 1))
            return False

        split.partition()
        while split.queue:
            assert not split.visit(accept)
        final = split.snapshot()
        assert final["root_open"] == final["leaf_open"] == 0
        assert not remaining and actual == expected
        assert sum(removed_counts) + len(expected) == len(oracle)
    return dict(cards=case.n, supplied=sum(map(len, crop.crib)), literal_keys=checked,
                prefix_keys=len(oracle), replayable_keys=len(actual), distinct_texts=len(set(actual.values())),
                removed_counts=removed_counts, widths=width_values, split=final, profile=profile.summary())


def tiny(policy):
    rng = Random(1674001)
    cases = []
    banks_by_layout = {}
    for index in range(16):
        n, a = (6, 2) if index % 2 == 0 else (7, 3)
        readers = [n * x // a for x in range(a)]
        if n not in banks_by_layout:
            all_rows = list(permutations(range(n)))
            banks_by_layout[n] = [[row for row in all_rows if legal(row, x, readers, "L1249", n)]
                                  for x in range(a)]
        banks = banks_by_layout[n]
        q = rng.sample(range(n), n)
        rows = [list(rng.choice(bank)) for bank in banks]
        named = {i: q[i] for i in rng.sample(range(n), n - (3 if index % 3 else 4))}
        fixed = {0: rows[0]}
        if a == 3 and index % 4 == 3:
            fixed[2] = rows[2]
        for _ in range(300):
            cuts = [rng.randrange(2, 7) for _ in range(3)]
            bodies = [[rng.randrange(a) for _ in range(cut + 3)] for cut in cuts]
            cipher = encrypt(bodies, q, rows, readers)
            if len({g for line, cut in zip(cipher, cuts, strict=True) for g in line[:cut]}) == n:
                break
        else:
            raise AssertionError("Tiny prefix coverage construction failed")
        crib = [line[:cut] + [None] * 3 for line, cut in zip(bodies, cuts, strict=True)]
        if index % 3 == 0:
            for _ in range(300):
                # Draw hidden glyphs using the observed deck alphabet. Preserve
                # the prefix and forbid adjacent repetitions, as in the puzzle.
                control = [line[:cut] for line, cut in zip(cipher, cuts, strict=True)]
                for line in control:
                    for _ in range(3):
                        line.append(rng.choice([g for g in range(n) if g != line[-1]]))
                case = LayoutCase(n, a, named, fixed, control, crib, "-", "-", readers)
                oracle, _ = enumerate_literal(case, prefix_case(case), banks)
                if oracle and all(text is None for text in oracle.values()):
                    break
            else:
                raise AssertionError("Could not construct a prefix-satisfying null")
        else:
            case = LayoutCase(n, a, named, fixed, cipher, crib, "-", "-", readers)
        cases.append(check_case(case, policy, banks) | dict(index=index, shuffle=index % 3 == 0))

    assert sum(row["replayable_keys"] == 0 and bool(row["removed_counts"]) for row in cases) >= 3
    assert all(row["replayable_keys"] > 0 for row in cases if not row["shuffle"])
    assert any(removed > 1 for row in cases for removed in row["removed_counts"])
    return dict(seed=1674001, cases=cases, literal_keys=sum(r["literal_keys"] for r in cases),
                prefix_keys=sum(r["prefix_keys"] for r in cases),
                replayable_keys=sum(r["replayable_keys"] for r in cases),
                clauses=sum(len(r["widths"]) for r in cases),
                no_full_replay=sum(r["replayable_keys"] == 0 for r in cases))


def keyed(packet_path, root_path, truth_path):
    data, root, truth = map(read, (packet_path, root_path, truth_path))
    traced = Replay(data)
    actual, failure = traced.decode(truth["T"], pushed(truth["T"], data["n"]))
    assert actual == truth["plaintext"] and failure is None
    physical = replay(data, truth, "L1249")
    crop = prefix_case(load_case(packet_path))
    tested = 0
    with Cadical300() as solver:
        pool, _ = stock(solver, crop, root)
        values = model_values(solver)
        assert solver.solve(assumptions=assumptions(pool, truth["q"], truth["T"]))
        key, _, text = extract(pool, data, values)
        assert key | {"plaintext": text} == {field: truth[field] for field in ("q", "T", "plaintext")}
        fallback = hidden = None
        for x, row in enumerate(truth["T"]):
            for change in (list(range(data["n"])), [row.index(i) for i in range(data["n"])]):
                if change == row or not legal(change, x, data["sites"], "L1249", data["n"]):
                    continue
                tested += 1
                rows = truth["T"].copy()
                rows[x] = change
                prefix_read = literal_read(crop.ciphertext, truth["q"], rows, crop.readers, crop.crib)
                if prefix_read is None:
                    bad = assumptions(pool, truth["q"], rows)
                    if fallback is None and FALSE not in bad:
                        assert not solver.solve(assumptions=bad)
                        fallback = dict(letter=x, new_row=change, prefix_sat=False, all_arcs_in_domain=True)
                    continue
                if decrypt(data["ciphertext"], truth["q"], rows, data["sites"]) is None:
                    assert solver.solve(assumptions=assumptions(pool, truth["q"], rows))
                    _, failure = traced.decode(rows, pushed(rows, data["n"]))
                    assert failure is not None
                    lits = failure.literals(pool)
                    assert all(lit in values for lit in lits)
                    hidden = dict(letter=x, new_row=change, prefix_sat=True, all_arcs_in_domain=True,
                                  failing_message=failure.message+1, failing_position=failure.position+1,
                                  clause_width=sum(lit > 1 for lit in lits))
                    pool.formula.add(*(-lit for lit in sorted(lits) if lit > 1))
                    assert not solver.solve(assumptions=assumptions(pool, truth["q"], rows))
                    assert solver.solve(assumptions=assumptions(pool, truth["q"], truth["T"]))
                    break
            if hidden is not None:
                break
    assert fallback or hidden
    return dict(round_trip=physical, legal_alternatives_checked=tested, legal_changed_row=hidden or fallback)


def run():
    configure()
    begin("STAGE1")
    preflight = read(OUT / "STAGE0.json")
    assert preflight["status"] == "PASS"
    manifest = read(MANIFEST)
    plant = manifest["inputs"]["fi0-960"]
    specs = [preflight["frozen"]["freeze"], plant["packet"], plant["root"], manifest["answers"]["fi0"]]
    paths = [ROOT / verify(spec)["path"] for spec in specs]
    limit_reads([*paths, OUT / "START.json", OUT / "STAGE1.json", OUT / "STAGE1.json.tmp"])
    small = tiny(read(paths[0])["split"])
    print(f"Exhaustive controls passed on {len(small['cases'])} tiny cases", flush=True)
    checkpoint("STAGE1", status="PASS", tiny=small, keyed=keyed(*paths[1:]))


if __name__ == "__main__":
    run()
