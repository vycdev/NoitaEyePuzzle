"""Solve one practice packet with hard menus and free L1249 move sites."""

from collections import Counter
import ctypes as c
from pathlib import Path
import sys
from time import process_time

from b83_1757_common import ASSETS, LIBRARY, WORK, awake, packet_case, path, read, write


def rank_by_replay(packet, guess):
    import numpy as np

    ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
    scorer = c.CDLL(str(LIBRARY)).b83_scores
    scorer.argtypes = [ints, ints, ints, c.c_int, ints, ints, ints, ints, ints, ints]
    scorer.restype = None
    menus = guess["rankings"]
    counts = list(map(len, menus))
    lengths = list(map(len, packet["crib"]))
    flat = lambda rows: [value for row in rows for value in row]
    ints_array = lambda values: np.asarray(values, dtype=np.intc)
    scores = np.empty(sum(counts), dtype=np.intc)
    scorer(ints_array(flat(packet["ciphertext"])),
           ints_array(flat([[-1 if x is None else x for x in row] for row in packet["crib"]])),
           ints_array(lengths), len(lengths), ints_array(guess["q"]), ints_array(packet["sites"]),
           ints_array(guess["T"]), ints_array(counts), ints_array(flat(menus)), scores)
    indices, pos = [], 0
    for count in counts:
        indices.append(sorted(range(count), key=lambda i: (-int(scores[pos + i]), i)))
        pos += count
    return indices


def site_controls():
    from contextlib import nullcontext

    from cs1464_engine import legal_rows
    from dc1483_lean import CompactTransport
    from ds1484_packets import legal_row
    from pysat.solvers import Cadical300
    from sc1409_replay_sat import Permutation, Formula, TRUE

    def encoding(solver, n, x, readers, masks=None):
        formula = Formula(solver)
        allowed = masks or [(1 << n) - 1] * n
        domains = [sum(1 << dest for dest in range(n)
                       if (allowed[dest] >> old) & 1
                       and (x != 0 or dest == (old - 1) % n)
                       and not (old == readers[x] and dest in readers))
                   for old in range(n)]
        move = Permutation(formula, domains)
        # Use the same canonical site variables as the production reader.
        pool = object.__new__(CompactTransport)
        pool.n, pool.formula, pool.factors = n, formula, {}
        formula.section = lambda name: nullcontext()
        pool.factor(move)
        return move

    small, full = [], []
    for n, readers in ((9, [0, 3, 6]), (11, [0, 3, 7])):
        for x in range(len(readers)):
            expected = {tuple(row) for row in legal_rows(n) if legal_row(row, x, readers, n)}
            actual = set()
            with Cadical300() as solver:
                move = encoding(solver, n, x, readers)
                while solver.solve():
                    model = set(solver.get_model())
                    selected = move.selected(model, inverse=True)
                    row = tuple((old - 1) % n for old in selected)
                    assert row in expected and row not in actual
                    actual.add(row)
                    solver.add_clause([-lit for dest, old in enumerate(selected)
                                       if (lit := move.inverse[dest][old]) != TRUE])
            assert actual == expected
            small.append(dict(cards=n, letter=x, legal_rows=len(actual)))
    for tag, letters in (("en1", (9, 16)), ("fi1", (5, 12))):
        case = packet_case(tag)
        packet, root, truth = [read(path(case[k])) for k in ("packet", "root", "truth")]
        n, readers = packet["n"], packet["sites"]
        for x in letters:
            with Cadical300() as solver:
                move = encoding(solver, n, x, readers, root["root_domains"][x * n:(x + 1) * n])
                row = truth["T"][x]
                arcs = [move.inverse[dest][(source + 1) % n] for dest, source in enumerate(row)]
                assert solver.solve(assumptions=arcs)
                assert [(p - 1) % n for p in move.selected(set(solver.get_model()), inverse=True)] == row
            full.append(dict(case=tag, letter=x, satisfiable=True))
    return dict(exhaustive=small, full_size=full)


def controls(output):
    from fp1737_opened import make_case
    from nj1606_common import replay

    book = path(read(WORK / "intake.json")["known_book"])
    packet, key = make_case("b83-1757-control", book, (1757001, 1757083))
    known = replay(packet, key, "L1249")
    assert known["messages"] == 9 and known["letters"] == 1027
    archive = {}
    for tag in ("en1", "fi1", "en0", "fi0", "open-en720"):
        row = packet_case(tag)
        packet, key = [read(path(row[k])) for k in ("packet", "truth")]
        archive[tag] = replay(packet, key, "L1249")
        assert archive[tag]["messages"] == 9 and archive[tag]["letters"] == 1027
    write(output, dict(known_key=known, archived_round_trips=archive, site_encoding=site_controls()))


def narrowed_domains(case, root, menus, free):
    n = case.n
    masks = root["root_domains"].copy()
    admissions = {}
    for x, menu in enumerate(menus):
        if x in free or x in case.moves:
            continue
        offset = x * n
        prior = masks[offset:offset + n]
        rows = [row for row in menu if all(mask & (1 << ((old + 1) % n))
                                           for old, mask in zip(row, prior, strict=True))]
        if not rows:
            return None, {}
        union = [0] * n
        for row in rows:
            for i, old in enumerate(row):
                union[i] |= 1 << ((old + 1) % n)
        masks[offset:offset + n] = union
        admissions[x] = rows
    return dict(root, root_domains=masks), admissions


def assert_menus(pool, admissions):
    for x, rows in admissions.items():
        if len(rows) == 1:
            continue
        formula = pool.formula
        move = pool.moves[x]
        guards = []
        for row in rows:
            guard = formula.fresh()
            guards.append(guard)
            for new, old in enumerate(row):
                formula.add(-guard, move.inverse[new][(old + 1) % pool.n])
        formula.exactly_one(guards)
        formula.phases.append(guards[0])


def narrowed_incumbent(case, root, rows, free):
    from rr1702_solver import pull_rows, restrict_root

    return restrict_root(case, root, pull_rows(case, rows), free)[0]


def solve_variant(case, root, guess, menus, free, name, cpu_stop, end, snapshot):
    from cg1426_pool import MeteredFormula, ProjectedModel
    from cw1656_worker import timed_solver
    from dc1483_lean import CompactPool
    from sc1409_sat import FixedValues
    from wt1694_solver import key_phases, solver_for

    report = dict(arm=name, status="BUILDING", q_hinted_only=True, candidate_keys=0, replay_failures=0,
                  solve_calls=0, largest_failure_positions=[None] * len(case.crib))
    start = process_time()
    snapshot(report)
    if name != "all-menu":
        rows = [row[0] for row in menus]
        root = narrowed_incumbent(case, root, rows, free)
        menus = [[row] for row in rows]
        if root is None:
            report["status"] = "INCUMBENT_PREFIX_CONFLICT"
            snapshot(report)
            return None, report
    root, admissions = narrowed_domains(case, root, menus, free)
    if root is None:
        report["status"] = "MENU_PREFIX_CONFLICT"
        snapshot(report)
        return None, report

    with solver_for("stock") as solver:
        formula = MeteredFormula(solver)
        pool = CompactPool(formula, case, root, 0)
        assert pool.names is not None
        with formula.section("hard_menus"):
            assert_menus(pool, admissions)
        for x in free:
            if x not in case.moves:
                pool.factor(pool.moves[x])
        pool.prepare("B")
        solver.set_phases(key_phases(pool, guess))
        model = ProjectedModel(FixedValues(solver))
        report["build_cpu_seconds"] = round(process_time() - start, 3)
        last = 0.

        def progress(status):
            nonlocal last
            last = process_time()
            report.update(status=status, sat=solver.accum_stats(), cnf=formula.counts(),
                          topology=dict(pool.topology), cpu_seconds=round(last - start, 3), end_awake=end)
            snapshot(report)

        progress("SEARCHING")
        with timed_solver(solver, ASSETS / "deadline.dylib") as (deadline, _hit):
            while process_time() < cpu_stop and awake() < end:
                deadline(min(end, awake() + max(1., (cpu_stop - process_time()) * 1.6)))
                solver.conf_budget(240)
                solver.dec_budget(max(12000, 2 * formula.variables))
                result = solver.solve_limited()
                report["solve_calls"] += 1
                if result is False:
                    progress("UNSAT")
                    return None, report
                if result is True:
                    report["candidate_keys"] += 1
                    key, pushes = pool.candidate(model)
                    text, failures = pool.trace(key, pushes, model)
                    if not failures:
                        key["plaintext"] = text
                        progress("LEGAL_KEY")
                        return key, report
                    report["replay_failures"] += len(failures)
                    for trace, index, partial, glyph in failures:
                        msg = next(i for i, p in enumerate(pool.paths) if p is trace)
                        prior = report["largest_failure_positions"][msg]
                        report["largest_failure_positions"][msg] = max(index, prior if prior is not None else 0)
                        pool.extend(trace, index + 1)
                        pool.explain(key, pushes, trace, index, partial, glyph)
                if process_time() - last >= 5:
                    progress("SEARCHING")
        progress("CPU_OR_AWAKE_LIMIT")
    return None, report


def hybrid(packet_path, root_path, guess_path, output, cap, end, *letters):
    from cl1466_engine import load_case
    from nj1606_common import replay

    cap, end = float(cap), float(end)
    start = process_time()
    free = tuple(map(int, letters))
    packet, root, guess = map(read, (packet_path, root_path, guess_path))
    case = load_case(packet_path)
    assert all(0 < x < case.a and x not in case.moves for x in free)
    assert len(free) == len(set(free)) <= 4
    menus = guess["rankings"]
    ordering = rank_by_replay(packet, guess)
    promoted = [[menu[i] for i in order] for menu, order in zip(menus, ordering, strict=True)]
    recolored = dict(guess, T=[menu[0] for menu in promoted])
    reports = []

    def snapshot(row):
        write(output, dict(status="SEARCHING", free=free, arms=[*reports, row],
                           promoted_original_rank=[i[0] + 1 for i in ordering]))

    for name, active, preferred, stop in (
        ("replay-promoted-incumbent", promoted, recolored, start + 360),
        ("original-incumbent", menus, guess, start + 630),
        ("all-menu", promoted, recolored, start + cap - 7),
    ):
        if process_time() >= min(stop, start + cap - 7) or awake() >= end:
            continue
        if name == "original-incumbent" and [row[0] for row in promoted] == guess["T"]:
            continue
        key, report = solve_variant(case, root, preferred, active, free, name, min(stop, start + cap - 7),
                                    end, snapshot)
        reports.append(report)
        if key is not None:
            assert all(x in free or x in case.moves or row in menus[x] for x, row in enumerate(key["T"]))
            assert all(key["T"][x] == row for x, row in case.moves.items())
            physical = replay(packet, key, "L1249")
            write(output, dict(status="LEGAL_KEY", key=key, physical=physical, free=free, arms=reports,
                               promoted_original_rank=[i[0] + 1 for i in ordering]))
            return
        if name == "all-menu" and report["status"] in {"UNSAT", "MENU_PREFIX_CONFLICT"}:
            write(output, dict(status="RESTRICTED_UNSAT", free=free, arms=reports,
                               promoted_original_rank=[i[0] + 1 for i in ordering]))
            return
    write(output, dict(status="TIME_CAP", free=free, arms=reports, promoted_original_rank=[i[0] + 1 for i in ordering]))


def main(limit, action, *args):
    import sh1723_guarded_worker as guarded

    guarded.worker.ASSETS = ASSETS
    guarded.check_limit(int(limit))
    if action == "probe":
        guarded.probe()
    elif action == "controls":
        controls(Path(args[0]))
    elif action == "hybrid":
        hybrid(*map(Path, args[:4]), *args[4:])
    else:
        raise ValueError(action)


if __name__ == "__main__":
    main(*sys.argv[1:])
