"""Joint row restrictions for the archived, exact L1249 puzzle reader."""

from contextlib import ExitStack
from itertools import combinations
from math import comb
from time import process_time

from ft1578_runtime import awake, read, write
from ml1870_arm import shape
from wr1784_repair import fits, masks_for


def candidate_count(masks):
    """Count identity, oriented triangles and disjoint pairs of mutual arcs."""
    n = len(masks)
    arcs = [{src for src in range(n) if mask & 1 << ((src + 1) % n)}
            for mask in masks]
    required = {dest for dest, src in enumerate(arcs) if dest not in src}
    if len(required) > 4:
        return 0
    triangles = 0
    if len(required) <= 3:
        for a, b, c in combinations(range(n), 3):
            if required <= {a, b, c}:
                triangles += int(b in arcs[a] and c in arcs[b] and a in arcs[c])
                triangles += int(c in arcs[a] and a in arcs[b] and b in arcs[c])
    mutual = [(a, b) for a, b in combinations(range(n), 2) if b in arcs[a] and a in arcs[b]]
    pairs = 0
    # Require every site whose advance-only arc is absent, by inclusion-exclusion.
    for size in range(len(required) + 1):
        for omitted in combinations(sorted(required), size):
            degrees = [0] * n
            count = 0
            for a, b in mutual:
                if a not in omitted and b not in omitted:
                    count += 1
                    degrees[a] += 1
                    degrees[b] += 1
            disjoint = comb(count, 2) - sum(comb(degree, 2) for degree in degrees)
            pairs += (-1) ** size * disjoint
    return int(not required) + triangles + pairs


def constrain_menus(pool, menus):
    """Bind each retained row to one archived move. Free rows keep the exact law."""
    from sc1409_replay_sat import FALSE, TRUE

    formula = pool.formula
    with formula.section("rf1892_retained_lists"):
        for x, rows in menus.items():
            choices = []
            for row in rows:
                arcs = [pool.moves[x].inverse[dest].get((old + 1) % pool.n, FALSE)
                        for dest, old in enumerate(row)]
                if FALSE in arcs:
                    continue
                choice = formula.fresh()
                for arc in arcs:
                    if arc != TRUE:
                        formula.add(-choice, arc)
                choices.append(choice)
            formula.add(*choices)


def retained_masks(case, root, stored, freed):
    """Add the per-column union of retained lists as exact necessary masks."""
    domains = root["root_domains"].copy()
    menus = {}
    n = case.n
    for x, rows in enumerate(stored):
        if x in freed or x in case.moves:
            continue
        local = masks_for(root, x, n)
        rows = [row for row in rows if shape(row) and fits(row, local, n)]
        menus[x] = rows
        unions = [0] * n
        for row in rows:
            for dest, old in enumerate(row):
                unions[dest] |= 1 << ((old + 1) % n)
        domains[x*n:(x+1)*n] = unions
    return dict(root, root_domains=domains), menus


def release(case, root, first, manifest, end, timer_path, output, native):
    """Use the reader's ordinary prefix propagation and lazy full-message replay."""
    from ch1704_solver import with_deadline
    from cw1656_worker import timed_solver
    from rr1702_solver import BranchTimeout
    from sp1710_search import PrefixReplay, RepairPuzzle, checked
    from wr1784_repair import menus as merge_menus
    from wt1694_solver import solver_for

    start = process_time()
    freed = frozenset(manifest["released"])
    n = case.n
    state = dict(status="SEARCHING", phase="initial", key=None, released=sorted(freed), events=[])

    def save(phase, **fields):
        state.update(phase=phase, cpu_seconds=round(process_time() - start, 5), **fields)
        write(output, state)

    def finish(key, phase):
        assert all(tuple(key["T"][x]) in rows for x, rows in retained.items())
        save(phase, status="LEGAL_KEY", key=key, replay=checked(case, key))

    def solve_exact(narrowed, guess, scope, stop, menus=None):
        save(scope, build_started_cpu=round(process_time() - start, 5))
        with solver_for("stock") as solver:
            def build():
                formula = PrefixReplay(solver, case, narrowed, guess)
                if menus is not None and formula.pool.names is not None:
                    constrain_menus(formula.pool, menus)
                return formula

            try:
                formula = with_deadline(stop, build)
            except BranchTimeout:
                return "TIME_CAP", None
            def snapshot(force=False):
                if force or process_time() - snapshot.last >= 10:
                    snapshot.last = process_time()
                    save(scope, formula=formula.stats())

            snapshot.last = 0
            snapshot(True)
            with timed_solver(solver, timer_path) as timer:
                verdict, key, _ = formula.test([], stop, timer, snapshot=snapshot)
            snapshot(True)
            return verdict, key

    assert not freed.intersection(case.moves)
    if not root["root_consistent"]:
        return save("unrestricted prefix propagation", status="PROVED_KEYLESS")
    counts = {x: candidate_count(masks_for(root, x, n)) for x in sorted(freed)}
    stored = merge_menus(manifest["menus"], first)
    root_lists, retained = retained_masks(case, root, stored, freed)
    save("counted released domains", root_candidate_counts=counts,
         retained_list_sizes={x: len(rows) for x, rows in retained.items()})
    if not all(counts.values()) or not all(retained.values()):
        return save("empty row domain", status="SCOPED_UNSAT")

    guess = first["guess"]
    with ExitStack() as stack:
        puzzle = RepairPuzzle(stack, case, root_lists, guess, end, native)
        active = puzzle.all_rows - freed
        narrowed, reason = puzzle.narrow(active)
        if narrowed is not None:
            save("winner-held prefix propagation")
            native_root = puzzle.propagate(active, end)
            if native_root and native_root["root_consistent"]:
                masks = [a & b for a, b in zip(narrowed["root_domains"],
                                              native_root["root_domains"], strict=True)]
                if all(masks):
                    narrowed = dict(narrowed, root_domains=masks)
                    save("winner-held prefix propagation", narrowed_candidate_counts={
                        x: candidate_count(masks_for(narrowed, x, n)) for x in sorted(freed)})
                    key = puzzle.prefix_witness(masks)
                    if key:
                        return finish(key, "winner-held propagated rows and reset")
                else:
                    narrowed = None
            elif native_root:
                narrowed = None
        if narrowed is not None:
            # Save most of the allowance for the original full list domains.
            stop = min(end, awake() + manifest["winner_awake_seconds"])
            verdict, key = solve_exact(narrowed, guess, "winner-held exact replay", stop)
            if key:
                return finish(key, "winner-held exact replay")
        else:
            verdict = reason or "native prefix contradiction"
        state["events"].append(dict(phase="winner-held", verdict=verdict,
                                    cpu_seconds=round(process_time() - start, 5)))
    verdict, key = solve_exact(root_lists, guess, "list-held exact replay", end, retained)
    if key:
        return finish(key, "list-held exact replay")
    save("list-held exact replay", status="SCOPED_UNSAT" if verdict == "UNSAT" else verdict)


def worker(memory, phase, *args):
    from pathlib import Path
    from unittest.mock import patch
    import ml1870_arm
    import wr1784_repair
    import wr1784_rule
    import wr1784_worker

    assets, work = map(Path, args[:2])
    wr1784_rule.WORK = work
    wr1784_rule.ASSETS = assets
    wr1784_rule.SOUND_ROOT = assets / "sound-root.dylib"
    with ml1870_arm.install(), ExitStack() as stack:
        if phase == "release":
            stack.enter_context(patch.object(wr1784_repair, "search", release))
        wr1784_worker.main(memory, "reader", *args[2:])
