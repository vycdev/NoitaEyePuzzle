"""Split a stock width-five practice formula on moved-site indicators."""
from collections import Counter
import ctypes
from itertools import product
from pathlib import Path
import sys
from time import process_time

from cg1426_pool import ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from cu1651_worker import bounded, support
from fm1577_common import awake, read, replay, write
from fm1577_encoding import build, opening_root, witness
from fm1577_worker import limit_reads
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues, SEED
from sl1653_space import support_sets
from wf1635_search import move_width


def prepare(solver, case):
    opening = opening_root(case, "W5")
    pool = build(solver, case, "W5", opening)
    assert not pool.deferred_copies
    solver.set_phases(pool.formula.phases)
    return pool, opening


def lookahead(solver, pool, letters, settings):
    frequency = Counter(x for body in pool.case.crib for x in body)
    viable, constants, forced = [], 0, 0
    for letter in ((26,) if settings["letter_26_first"] else letters):
        for site in range(pool.n):
            lit = support(pool, letter, site)
            if abs(lit) == TRUE:
                constants += 1
                continue
            plus, after_plus = solver.propagate(assumptions=[lit])
            minus, after_minus = solver.propagate(assumptions=[-lit])
            if not (plus and minus and after_plus and after_minus):
                forced += 1
                continue
            counts = len(after_plus), len(after_minus)
            viable.append(dict(letter=letter, site=site, propagated=counts,
                               score=(1 + counts[0]) * (1 + counts[1])))
    ranked = sorted(viable, key=lambda r: (-r["score"], -frequency[r["letter"]],
                                           r["letter"], r["site"]))
    chosen, used = [], Counter()
    for row in ranked:
        letter = row["letter"]
        if used[letter] < settings["per_letter"]:
            used[letter] += 1
            chosen.append(row)
            if len(chosen) == settings["flag_count"]:
                break
    return chosen, dict(scored=len(ranked), constants=constants, forced=forced)


def coordinates(plan):
    return [(row["letter"], row["site"]) for row in plan]


def condition(split, bits):
    return [lit if moved else -lit for lit, moved in zip(split, bits)]


def partition(solver, pool, opening, letters, plan, progress=lambda: None):
    """Check every leaf locally, and propagate each prefix until a contradiction."""
    locations = coordinates(plan)
    flags = [support(pool, x, site) for x, site in locations] if pool.names else [TRUE] * len(plan)
    leaves = list(product((0, 1), repeat=len(flags)))
    row_projections, counts = {}, {}
    if opening["status"] != "UNSAT":
        for letter in letters:
            offset = letter * pool.n
            domains = opening["root_domains"][offset:offset + pool.n]
            flagged = sum(1 << site for x, site in locations if x == letter)
            projections = set()
            count = 0
            for moved in support_sets(domains):
                projections.add(moved & flagged)
                count += 1
            counts[letter] = count
            row_projections[letter] = projections
            progress()
    row_dropped = set()
    for bits in leaves:
        moved = Counter()
        for (letter, site), active in zip(locations, bits, strict=True):
            if active:
                moved[letter] |= 1 << site
        if any(moved[letter] not in valid for letter, valid in row_projections.items()):
            row_dropped.add(bits)

    propagated, rejected, tested = [], [], 0

    def visit(prefix):
        nonlocal tested
        tested += 1
        assumptions = condition(flags, prefix)
        if not solver.propagate(assumptions=assumptions)[0]:
            rejected.append(prefix)
        elif len(prefix) == len(flags):
            propagated.append(prefix)
        else:
            visit(prefix + (0,))
            visit(prefix + (1,))
        progress()

    visit(())
    assert len(propagated) + sum(1 << (len(flags) - len(p)) for p in rejected) == len(leaves)
    remaining = [bits for bits in propagated if bits not in row_dropped]
    return flags, remaining, rejected, row_dropped, dict(
        row_support_counts=counts, propagation_probes=tested, leaves=len(leaves),
        row_rejected=len(row_dropped), row_only=len(propagated) - len(remaining),
        propagation_rejected=len(leaves) - len(propagated))


def search(data, case, deadline, settings, named_letters, fixed_plan, publish):
    start, cpu_start = awake(), process_time()
    status, phase = "RUNNING", "build"
    plan, look, filter_stats, spent, rounds, proofs = [], {}, {}, {}, [], []
    pruned, row_rejects, cap_leaves = [], [], []
    certificate, verified = None, None
    remaining = []
    last = 0
    with move_width(5), CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        pool, opening = prepare(solver, case)
        build_seconds = awake() - start
        values = ProjectedModel(FixedValues(solver))

        def snapshot(force=False):
            nonlocal last
            now = awake()
            if not force and now - last < 4:
                return
            last = now
            publish(dict(status=status, phase=phase, elapsed_seconds=now-start,
                         cpu_seconds=process_time()-cpu_start, build_seconds=build_seconds,
                         split=plan, lookahead=look, filters=filter_stats,
                         propagation_prefixes=pruned, row_rejected_leaves=row_rejects,
                         sat_refutations=proofs, rounds=rounds, leaf_slice_seconds=spent,
                         capped_leaves=cap_leaves,
                         open_leaves=sorted(remaining + cap_leaves) if filter_stats else None,
                         verification_seconds=verified, certificate=certificate,
                         cnf=pool.formula.counts(), solver=solver.accum_stats(),
                         peak_rss_bytes=peak_rss()))

        phase = "rank"
        snapshot(True)
        if fixed_plan is not None:
            plan = [dict(letter=x, site=site) for x, site in fixed_plan]
            look = dict(source="matched plant flags")
        elif pool.names is not None and solver.propagate()[0]:
            plan, look = lookahead(solver, pool, named_letters, settings)
        phase = "pre_sat_filters"
        snapshot(True)
        flags, remaining, pruned, rejected, filter_stats = partition(
            solver, pool, opening, named_letters, plan, snapshot)
        row_rejects = sorted(rejected)
        filter_stats["seconds_from_start"] = awake() - start
        phase = "round_robin"
        snapshot(True)

        while remaining and awake() < deadline - .4:
            # Budget one bounded native call per surviving leaf per round.
            levels = settings["conflict_ladder"]
            level = levels[min(len(rounds), len(levels) - 1)]
            summary = dict(level=level, entering=len(remaining), slices=0,
                           sat_closed=0, retired=0, seconds=0., conflicts=0)
            rounds.append(summary)
            round_start = awake()
            before = solver.accum_stats()["conflicts"]
            for bits in remaining[:]:
                if awake() >= deadline - .4 or certificate is not None or not remaining:
                    break
                if bits not in remaining:
                    continue  # An earlier refutation covered this leaf.
                assumptions = condition(flags, bits)
                trial_start = awake()
                found = bounded(solver, pool, assumptions, level)
                key = "".join(map(str, bits))
                spent[key] = spent.get(key, 0.) + awake() - trial_start
                summary["slices"] += 1
                if found is False:
                    core = set(solver.get_core() or ())
                    assert core <= set(assumptions)
                    # The shortest leading prefix containing the core is incompatible.
                    # Retain actual prefix coordinates even if the core is noncontiguous.
                    size = 1 + max((i for i, lit in enumerate(assumptions) if lit in core), default=-1)
                    prefix = bits[:size]
                    live = [leaf for leaf in remaining if leaf[:size] != prefix]
                    retired = [leaf for leaf in cap_leaves if leaf[:size] != prefix]
                    closed = len(remaining) + len(cap_leaves) - len(live) - len(retired)
                    assert closed > 0
                    remaining, cap_leaves = live, retired
                    proofs.append(dict(prefix=prefix, core=sorted(core), newly_closed=closed,
                                       elapsed_seconds=awake()-start))
                    summary["sat_closed"] += closed
                elif found is True:
                    certificate = witness(pool, values)[0]
                    assert all((certificate["T"][x][site] != site) == bit
                               for (x, site), bit in zip(coordinates(plan), bits, strict=True))
                    assert replay(data, certificate, "W5") == len(case.ciphertext)
                    verified = awake() - start
                    remaining.remove(bits)
                elif spent[key] >= settings["per_leaf_awake_seconds"]:
                    remaining.remove(bits)
                    cap_leaves.append(bits)
                    summary["retired"] += 1
                summary.update(seconds=awake()-round_start,
                               conflicts=solver.accum_stats()["conflicts"]-before)
                snapshot()
            if certificate is not None:
                break
        status = "SAT" if certificate is not None else "TIME_CAP" if remaining or cap_leaves else "UNSAT"
        assert (filter_stats["propagation_rejected"] + filter_stats["row_only"]
                + sum(p["newly_closed"] for p in proofs) + len(remaining) + len(cap_leaves)
                + int(certificate is not None)) == filter_stats["leaves"]
        snapshot(True)


def main(output, deadline, packet, frozen, tag, matched_output):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([packet, frozen, matched_output, output, output.with_suffix(".json.tmp")])
    data, case = read(packet), load_case(packet)
    assert not case.names and not case.moves and sum(map(len, case.crib)) == 1027
    assert all(None not in line for line in case.crib)
    settings = read(frozen)
    letters = settings["letters"][tag]
    frequency = Counter(x for body in case.crib for x in body)
    assert sorted(frequency, key=lambda x: (-frequency[x], x))[:3] == letters
    if matched_output:
        # This file contains only public split coordinates, never a solution.
        fixed_plan = read(matched_output)["coordinates"]
    else:
        fixed_plan = None
    search(data, case, deadline, settings, letters, fixed_plan, lambda row: write(output, row))


if __name__ == "__main__":
    out, limit, source, freeze, root, matched = sys.argv[1:]
    main(Path(out), float(limit), Path(source), Path(freeze), root,
         Path(matched) if matched != "-" else None)
