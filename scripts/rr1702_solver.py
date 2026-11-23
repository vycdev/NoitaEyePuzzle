"""Exact bounded row repairs on the step 1694 practice-puzzle formula."""

from collections import Counter
from itertools import combinations
import json
import os
from pathlib import Path
import signal
from time import process_time

from ds1484_packets import decrypt, encrypt, legal_row
from ft1578_runtime import awake, read, write
from nm1399_run import physical
from sc1409_replay_sat import FALSE
from wt1694_solver import key_phases, limit_search_reads, solver_for, stock

WINDOW = 16
DIVERGENCES = 10
BRANCH_CAPS = (30, 20, 60)


def prefixes(case):
    result = []
    for text, cipher in zip(case.crib, case.ciphertext, strict=True):
        end = text.index(None) if None in text else len(text)
        assert all(x is None for x in text[end:])
        result.append((text[:end], cipher[:end]))
    return result


def used_rows(case):
    return sorted({x for row, _ in prefixes(case) for x in row[:-1]} - case.moves.keys())


def order_rows(case, guess, core_counts):
    supplied = prefixes(case)
    predicted = encrypt([row for row, _ in supplied], guess["q"], guess["T"], case.readers)
    diffs, scores, hits = [], Counter(), 0
    for m, ((text, given), actual) in enumerate(zip(supplied, predicted, strict=True)):
        for i, (left, right) in enumerate(zip(given, actual, strict=True)):
            hits += left == right
            if left != right and len(diffs) < DIVERGENCES:
                diffs.append([m, i])
                scores.update(text[max(0, i - WINDOW):i])
    order = sorted(used_rows(case), key=lambda x: (-scores[x], -core_counts.get(x, 0), x))
    return dict(order=order, scores={str(x): scores[x] for x in order},
                first_mismatches=diffs, core_counts={str(x): core_counts.get(x, 0) for x in order},
                hits=hits, supplied=sum(len(row) for row, _ in supplied))


def schedule(order):
    scores = {int(x): s for x, s in order["scores"].items()}
    ranked = order["order"]
    for k, rows in enumerate((ranked, ranked, ranked[:8]), 1):
        choices = list(combinations(rows, k))
        # Python's stable sort breaks equal totals by the frozen individual order.
        yield from sorted(choices, key=lambda group: -sum(scores[x] for x in group))


def pull_rows(case, rows):
    assert all(legal_row(row, x, case.readers, case.n) for x, row in enumerate(rows))
    return [[(old + 1) % case.n for old in row] for row in rows]


def anchored_segments(case, rows, freed):
    """Find the observations on each side of every unknown update.

    Fixed updates relabel slots in a segment. Its observations therefore constrain
    one common bijection. All starting segments share the actual reset bijection.
    A conflict here rules out every assignment of the freed rows and reset names.
    """
    n = case.n
    identity = list(range(n))
    initial, initial_inverse = [-1] * n, [-1] * n
    for slot, glyph in case.names.items():
        initial[slot], initial_inverse[glyph] = glyph, slot
    links = []
    for text, cipher in prefixes(case):
        labels, inverse, slots = initial, initial_inverse, identity
        for i, (x, glyph) in enumerate(zip(text, cipher, strict=True)):
            slot = slots[case.readers[x]]
            if labels[slot] not in (-1, glyph) or inverse[glyph] not in (-1, slot):
                return None
            labels[slot], inverse[glyph] = glyph, slot
            if i + 1 == len(text):
                break
            if x in freed:
                following = [-1] * n
                links.append((x, labels, slots, following))
                labels, inverse, slots = following, [-1] * n, identity
            else:
                slots = [slots[old] for old in rows[x]]
    return initial, links


def restrict_root(case, root, pulled, freed):
    """Intersect the 1694 domains with fixed routes and one-update observations."""
    n = case.n
    segments = anchored_segments(case, pulled, freed)
    if segments is None:
        return None, "inconsistent fixed segment"
    initial, links = segments
    masks = root["root_domains"].copy()
    for x, row in enumerate(pulled):
        if x not in freed:
            for new, old in enumerate(row):
                masks[x * n + new] &= 1 << old
    for x, left, slots, right in links:
        known = {left[origin]: old for old, origin in enumerate(slots) if left[origin] != -1}
        known_slots = sum(1 << old for old in known.values())
        for new, glyph in enumerate(right):
            if glyph != -1:
                masks[x * n + new] &= (1 << known[glyph] if glyph in known else ~known_slots)
    named = sum(1 << glyph for glyph in initial if glyph != -1)
    for slot, glyph in enumerate(initial):
        masks[case.a * n + slot] &= (1 << glyph if glyph != -1 else ~named)
    if not all(masks[:(case.a + 1) * n]):
        return None, "empty arc or reset domain"
    for x in freed:
        domain = masks[x * n:(x + 1) * n]
        if sum(not (mask & (1 << ((j + 1) % n))) for j, mask in enumerate(domain)) > 4:
            return None, "more than four forced move endpoints"
        if all(mask.bit_count() == 1 for mask in domain):
            row = [(mask.bit_length() - 2) % n for mask in domain]
            if not legal_row(row, x, case.readers, n):
                return None, "forced row is illegal"
    return dict(root, root_domains=masks), None


def reset_witness(case, rows, pulled):
    """Try the unchanged move rows with reset names inferred from the crib."""
    segments = anchored_segments(case, pulled, ())
    if segments is None:
        return None
    q, _ = segments
    unused = iter(sorted(set(range(case.n)) - set(q)))
    q = [next(unused) if glyph == -1 else glyph for glyph in q]
    text = decrypt(case.ciphertext, q, rows, case.readers, case.crib)
    return dict(q=q, T=rows, plaintext=text) if text is not None else None


def top_two_gates(pool, rankings):
    formula = pool.formula
    gates = {}
    with formula.section("step1702_top_two"):
        for x, ranking in enumerate(rankings):
            if x in pool.case.moves:
                continue
            gate = gates[x] = formula.fresh()
            choices = []
            for row in ranking:
                arcs = [pool.moves[x].inverse[new].get((old + 1) % pool.n, FALSE)
                        for new, old in enumerate(row)]
                if FALSE in arcs:
                    continue
                choice = formula.fresh()
                choices.append(choice)
                for arc in arcs:
                    formula.add(-choice, arc)
            formula.add(-gate, *choices)
    return gates


def variant(case):
    return "stock" if case.n == 43 else "compact"


class BranchTimeout(Exception):
    pass


def timed_out(_signal, _frame):
    raise BranchTimeout


def solve_branch(case, root, guess, deadline, shared=None, assumptions=()):
    if shared is None:
        with solver_for(variant(case)) as solver:
            # A fixed companion is a constant permutation in this rebuild.
            # The alternate second pass keeps the same solver across branches.
            remaining = deadline - awake()
            if remaining <= 0:
                return "TIME_CAP", None, {}
            signal.setitimer(signal.ITIMER_REAL, remaining)
            try:
                pool = stock.build(solver, case, root, variant(case))
                solver.set_phases(key_phases(pool, guess))
            finally:
                signal.setitimer(signal.ITIMER_REAL, 0)
            return solve_branch(case, root, guess, deadline, (solver, pool))
    solver, pool = shared
    calls = 0
    before = solver.accum_stats()["conflicts"]
    result = None
    while awake() < deadline:
        solver.conf_budget(240)
        solver.dec_budget(max(12_000, 2 * pool.formula.variables))
        result = solver.solve_limited(assumptions=list(assumptions))
        calls += 1
        if result is not None:
            break
    stats = dict(calls=calls, conflicts=solver.accum_stats()["conflicts"] - before,
                 cnf=pool.formula.counts())
    if result is True:
        if awake() >= deadline:
            return "TIME_CAP", None, stats
        key, _ = stock.extract(pool, solver, "eager")
        return "SAT", key, stats
    return ("UNSAT" if result is False else "TIME_CAP"), None, stats


def check_certificate(case, key, rankings, freed, cut):
    for x, choices in enumerate(rankings):
        assert x in freed or key["T"][x] in choices[:cut]
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    return dict(messages=len(case.ciphertext), letters=sum(map(len, case.ciphertext)),
                forward=True, backward=True, legal=True)


def search(packet, root_path, first_path, plan_path, output, journal, deadline, parent):
    paths = [packet, root_path, first_path, plan_path, output,
             output.with_suffix(".json.tmp"), journal]
    limit_search_reads(paths)
    assert os.getppid() == parent
    signal.signal(signal.SIGALRM, timed_out)
    started, cpu = awake(), process_time()
    case, root = stock.load_case(packet), read(root_path)
    proposal, order = read(first_path), read(plan_path)
    rankings, guess = proposal["rankings"], proposal["guess"]
    rows = guess["T"]
    assert rows == [choices[0] for choices in rankings]
    assert order == order_rows(case, guess, {int(x): count for x, count in order["core_counts"].items()})
    pulled = pull_rows(case, rows)
    branches = list(schedule(order))
    counts = Counter()

    def attempt(pass_number, freed, cursor, shared=None, gates=None):
        assert os.getppid() == parent
        begin = awake()
        end = min(deadline, begin + BRANCH_CAPS[len(freed) - 1])
        base_key = reset_witness(case, rows, pulled) if pass_number == 1 and cursor == 0 else None
        if base_key is not None:
            verdict, key, details = "SAT", base_key, {"method": "reset names only"}
        elif pass_number == 1:
            narrowed, why = restrict_root(case, root, pulled, freed)
            if narrowed is None:
                verdict, key, details = "UNSAT", None, {"method": why}
            else:
                try:
                    verdict, key, details = solve_branch(case, narrowed, guess, end)
                except BranchTimeout:
                    verdict, key, details = "TIME_CAP", None, {"method": "formula build"}
        else:
            active = [gate for x, gate in gates.items() if x not in freed]
            verdict, key, details = solve_branch(case, root, guess, end, shared, active)
        if key is not None:
            audit = check_certificate(case, key, rankings, freed, pass_number)
            if awake() >= end:
                verdict, key = "TIME_CAP", None
        else:
            audit = None
        row = dict(pass_number=pass_number, freed=freed, status=verdict,
                   seconds=round(awake() - begin, 6), **details)
        log.write(json.dumps(row, sort_keys=True) + "\n")
        log.flush()
        counts[(pass_number, verdict)] += 1
        if key is not None:
            return dict(branch=row, certificate=key, independent=audit)

    result = None
    phase = "fixed"
    with journal.open("x") as log:
        for cursor, freed in enumerate(branches):
            if awake() >= deadline:
                break
            result = attempt(1, freed, cursor)
            if result:
                break
        if result is None and awake() < deadline:
            phase = "top_two_build"
            with solver_for(variant(case)) as solver:
                pool = stock.build(solver, case, root, variant(case))
                gates = top_two_gates(pool, rankings)
                solver.set_phases(key_phases(pool, guess))
                phase = "top_two"
                for cursor, freed in enumerate(branches):
                    if awake() >= deadline:
                        break
                    result = attempt(2, freed, cursor, (solver, pool), gates)
                    if result:
                        break
    status = "CERTIFIED" if result else "UNRESOLVED"
    write(output, dict(status=status, phase=phase, search_seconds=awake() - started,
                       cpu_seconds=process_time() - cpu, schedule_per_pass=len(branches),
                       counts={f"{pass_number}:{verdict}": count
                               for (pass_number, verdict), count in sorted(counts.items())},
                       **(result or {})))


if __name__ == "__main__":
    import sys

    packet, root, first, plan, output, journal, deadline, parent = sys.argv[1:]
    search(*map(Path, (packet, root, first, plan, output, journal)), float(deadline), int(parent))
