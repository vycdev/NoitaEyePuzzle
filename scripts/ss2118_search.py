"""Screen openings in a fixed placement order and retain every unresolved case."""

from collections import Counter
from hashlib import sha256
from statistics import median
from time import process_time

from sc2112_model import Budget, BudgetReached, new_solver
from sc2112_search import DEPTH, GRID, N, READERS, SIZES, WORD_CLASS, replay_pattern

from ss2118_model import FixedOpening
from ss2118_spaces import new_walk

CPU_SECONDS = 300
SLICES = (1, 4, 16, 64, CPU_SECONDS)


def time_curve(events, marks, total, status, cpu_s):
    rows = {}
    for tick in GRID:
        started = [row for row in events if row["start_cpu_s"] < tick]
        done = [row for row in started if row["end_cpu_s"] <= tick and row["finished_slice"]]
        resolved = {row["index"]: row["status"] for row in done if row["status"] != "DEFERRED"}
        prefixes = next((row for row in marks if row["cpu_s"] >= tick), None)
        before = next((row for row in reversed(marks) if row["cpu_s"] <= tick), None)
        rows[str(tick)] = dict(
            placements_started=len({row["index"] for row in started}),
            placements_refuted=sum(v == "EXHAUSTED" for v in resolved.values()),
            witnesses=sum(v == "WITNESS" for v in resolved.values()),
            inconclusive=len({row["index"] for row in started} - resolved.keys()),
            prefix_contradictions_lower=before["prefix_contradictions"] if before else 0,
            prefix_contradictions_upper=prefixes["prefix_contradictions"] if prefixes
                                       else total["prefix_contradictions"],
            verdict=status if cpu_s <= tick and status != "CAPPED" else "CAPPED")
    return rows


def screen(tree, bodies, total_placements, awake_end, awake, keep_key):
    budget = Budget(CPU_SECONDS, awake_end, awake)
    marks, events = [], []
    outer = Counter(prefixes=0, prefix_contradictions=0, offered=0)
    status, reason, witness = "CAPPED", None, None
    placements = {}
    glyphs = tree.gather(bodies)
    next_mark = 0
    projection_exhausted = False
    outer_cpu_s = 0.0

    def check():
        nonlocal next_mark
        now = budget.used()
        if next_mark < len(GRID) and now >= GRID[next_mark]:
            marks.append(dict(cpu_s=now, **outer))
            next_mark += 1
        budget.check()

    def attempt(index, placement, allowance):
        nonlocal witness
        began = process_time()
        cutoff = began + allowance
        build_cpu_s = None
        trace = dict(replays=0, deepest_replayed_cells=0)
        disposition, finished = "DEFERRED", True
        limit = None

        def guard():
            check()
            if process_time() >= cutoff:
                raise BudgetReached("SLICE")

        try:
            with new_solver() as sat:
                model = FixedOpening(tree, glyphs, N, READERS, SIZES, WORD_CLASS, placement, sat, guard)
                build_cpu_s = round(process_time() - began, 6)
                result, candidate = model.solve(telemetry=trace)
                if result:
                    replay_pattern(tree, glyphs, candidate)
                    space = len(candidate["sites"]) - 1
                    assert space == READERS - 1
                    assert tuple(a == space for a in candidate["pattern"]) == placement
                    guard()
                    witness = candidate
                    disposition = "WITNESS"
                else:
                    disposition = "EXHAUSTED"
        except BudgetReached as error:
            limit = str(error)
            finished = limit == "SLICE"
            if not finished:
                raise
        finally:
            events.append(dict(index=index, allowance=allowance, status=disposition,
                               start_cpu_s=round(began - budget.start, 6),
                               end_cpu_s=round(budget.used(), 6),
                               cpu_s=round(process_time() - began, 6), build_cpu_s=build_cpu_s,
                               finished_slice=finished, limit=limit, **trace))
        return disposition

    try:
        outer_started = process_time()
        try:
            projection, walk = new_walk(tree, glyphs, WORD_CLASS, check, outer)
        finally:
            outer_cpu_s += process_time() - outer_started
        with projection:
            candidates = walk.placements()
            while True:
                outer_started = process_time()
                try:
                    placement = next(candidates)
                except StopIteration:
                    projection_exhausted = True
                    break
                finally:
                    outer_cpu_s += process_time() - outer_started
                index = outer["offered"]
                result = attempt(index, placement, SLICES[0])
                if result == "WITNESS":
                    break
                if result == "DEFERRED":
                    placements[index] = placement
        if projection_exhausted:
            # Slices never exclude a placement. Revisit every deferred placement
            # if the projection finishes while the case still has CPU time.
            for allowance in SLICES[1:]:
                for index, placement in list(placements.items()):
                    check()
                    result = attempt(index, placement, allowance)
                    if result == "WITNESS":
                        break
                    if result == "EXHAUSTED":
                        del placements[index]
                if witness is not None or not placements:
                    break
        check()
        if witness is not None:
            status, reason = "WITNESS", "PHYSICAL_REPLAY"
        elif projection_exhausted and not placements:
            status, reason = "EXHAUSTED", "ALL_PLACEMENTS_CONTRADICTED"
        else:
            raise AssertionError("Unfinished search without a clock cap")
    except BudgetReached as error:
        reason = str(error)
        if status == "CAPPED":
            witness = None

    cpu_s = round(budget.used(), 6)
    times = sorted(row["cpu_s"] for row in events)
    resolved = {row["index"] for row in events if row["status"] in ("EXHAUSTED", "WITNESS")}
    witness_row = None
    if witness is not None:
        matching = [[clock + 1 for clock, node in enumerate(path)
                     if witness["pattern"][node] == READERS - 1] for path in tree.paths]
        witness_row = dict(space_clocks_1_based=matching, replayed_cells=sum(map(len, tree.paths)))
        if keep_key:
            witness_row["shared_state"] = witness
    marks.append(dict(cpu_s=cpu_s, **outer))
    row = dict(status=status, reason=reason, cpu_s=cpu_s, raw_placements=total_placements,
               projection_exhausted=projection_exhausted, outer_cpu_s=round(outer_cpu_s, 6),
               **outer, attempts=len(events), fully_refuted=sum(
                   row["status"] == "EXHAUSTED" for row in events),
               unresolved=outer["offered"] - len(resolved), witness=witness_row,
               attempts_cpu_s=dict(min=times[0], median=median(times), max=times[-1],
                                   sum=round(sum(times), 6)) if times else None,
               openings_sha256=sha256(b"".join(bytes(line[:DEPTH]) for line in bodies)).hexdigest())
    row["curve"] = time_curve(events, marks, outer, status, cpu_s)
    return row, events
