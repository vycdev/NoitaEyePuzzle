"""Rank and test exact changes to the selected W4 practice rows."""

from collections import Counter
from contextlib import ExitStack
from itertools import combinations, permutations, product
from math import comb, prod
from time import process_time

from ft1578_runtime import awake, read, write
from rr1702_solver import BranchTimeout, order_rows, reset_witness
from sp1710_search import RepairPuzzle, checked, initial_cores

PAIR_CPU = 1050
PAIR_BRANCH_SECONDS = 480
SINGLE_BRANCH_SECONDS = 25
MAX_SUPPORT_SETS = 20000
MAX_ROW_CANDIDATES = 256
MAX_COMBINATIONS = 4096
MAX_THREE_ROW_SCOPES = 24


def fits(row, masks, n):
    return all(mask & (1 << ((old + 1) % n)) for old, mask in zip(row, masks, strict=True))


def masks_for(root, x, n):
    return root["root_domains"][x*n:(x+1)*n]


def options(masks, n):
    """Enumerate legal-width completions when the necessary support is small."""
    mandatory = tuple(i for i, mask in enumerate(masks) if not mask & (1 << ((i + 1) % n)))
    if len(mandatory) > 4:
        return []
    optional = [i for i, mask in enumerate(masks) if i not in mandatory and mask.bit_count() > 1]
    counts = range(min(4 - len(mandatory), len(optional)) + 1)
    if sum(comb(len(optional), k) for k in counts) > MAX_SUPPORT_SETS:
        return None
    identity = list(range(n))
    rows = []
    for size in counts:
        for extra in combinations(optional, size):
            support = mandatory + extra
            for old in permutations(support):
                if any(dest == src or not masks[dest] & (1 << ((src + 1) % n))
                       for dest, src in zip(support, old, strict=True)):
                    continue
                row = identity.copy()
                for dest, src in zip(support, old, strict=True):
                    row[dest] = src
                rows.append(row)
                if len(rows) > MAX_ROW_CANDIDATES:
                    return None
    return rows


def menus(paths, first):
    # Keep the winning proposal first, then add novel stored support in start order.
    joined = [dict.fromkeys(map(tuple, row)) for row in first["rankings"]]
    for path in paths:
        rankings = read(path)["rankings"]
        for combined, menu in zip(joined, rankings, strict=True):
            combined.update(dict.fromkeys(map(tuple, menu)))
    return [tuple(values) for values in joined]


def plan(puzzle, first, stored):
    case, root, guess = puzzle.case, puzzle.root, puzzle.guess
    n = case.n
    cores = initial_cores(puzzle)
    local = [masks_for(root, x, n) for x in range(case.a)]
    forced = []
    for x in puzzle.rows:
        # A row with exactly one W4 completion cannot retain another proposal.
        # Try exact enumeration only when the root already forces departures.
        if any(not mask & (1 << ((i + 1) % n)) for i, mask in enumerate(local[x])):
            candidates = options(local[x], n)
            if candidates and len(candidates) == 1 and candidates[0] != guess["T"][x]:
                forced.append((x, candidates[0]))
    if forced:
        return forced, (), [], {}, []

    scores = order_rows(case, guess, Counter(x for core in cores for x in core))
    suspect = {
        x: sum(not (mask & (1 << ((old + 1) % n)))
               for old, mask in zip(guess["T"][x], local[x], strict=True))
        for x in puzzle.rows
    }
    supported = {
        x: sum(row != tuple(guess["T"][x]) and fits(row, local[x], n) for row in stored[x])
        for x in puzzle.rows
    }
    margins = first["margins"]
    weight = scores["scores"]

    def preference(group):
        return (-sum(suspect[x] for x in group), -sum(weight.get(str(x), 0) for x in group),
                sum(margins[x] for x in group), group)

    singles, branches, tallies = [], [], Counter()
    for size in (0, 1, 2):
        for group in combinations(puzzle.rows, size):
            if any(not c.intersection(group) for c in cores):
                tallies["core_rejected"] += 1
                continue
            narrowed, _ = puzzle.narrow(puzzle.all_rows.difference(group))
            if narrowed is None:
                tallies["prefix_rejected"] += 1
                continue
            if size < 2:
                singles.append((group, narrowed))
                continue
            # A compatible stored alternative marks an unselected option.
            # With none, the branch must try the implicit W4 row law.
            counts = [sum(row != tuple(guess["T"][x]) and fits(row, masks_for(narrowed, x, n), n)
                          for row in stored[x]) for x in group]
            category = (0 if sum(bool(c) for c in counts) == 1 else 1 if not any(counts) else 2)
            branches.append((category, preference(group), group, narrowed, counts))
    branches.sort(key=lambda branch: branch[:2])
    singles.sort(key=lambda branch: preference(branch[0]))
    diagnostics = dict(cores=[sorted(c) for c in cores], root_conflicting_cells=suspect,
                       root_compatible_menu_alternatives=supported, counts=dict(tallies),
                       first_mismatches=scores["first_mismatches"])
    triples = []
    for group in combinations(puzzle.rows, 3):
        if all(c.intersection(group) for c in cores):
            triples.append((preference(group), group))
    triples.sort()
    return forced, singles, branches, diagnostics, [row for _, row in triples[:MAX_THREE_ROW_SCOPES]]


def finite_witness(puzzle, group, narrowed, stored, end):
    """Try the exact narrow row sets when their Cartesian product is small."""
    guess, n = puzzle.guess, puzzle.case.n
    candidates = []
    for x in group:
        masks = masks_for(narrowed, x, n)
        values = options(masks, n)
        if values is None:
            values = [list(row) for row in stored[x] if fits(row, masks, n)][:8]
            if fits(guess["T"][x], masks, n):
                values.insert(0, guess["T"][x])
        candidates.append(values)
    configurations = prod(map(len, candidates))
    if not configurations or configurations > MAX_COMBINATIONS:
        return None, configurations
    for replacements in product(*candidates):
        if awake() >= end:
            break
        moves = guess["T"].copy()
        for x, row in zip(group, replacements, strict=True):
            moves[x] = row
        key = reset_witness(puzzle.case, moves, [[(old + 1) % n for old in row] for row in moves])
        if key:
            checked(puzzle.case, key)
            return key, configurations
    return None, configurations


def search(case, root, first, manifest, end, timer, output, native):
    import sp1710_search

    start = process_time()
    pair_cpu = manifest.get("pair_cpu", min(PAIR_CPU, manifest["reader_cpu"] * .72))
    concluded = {tuple(pair) for pair in manifest.get("concluded", ())}
    state = dict(status="SEARCHING", key=None, events=[], forced_rows=[], cpu_seconds=0,
                 previous_unsat_branches=len(concluded))

    def save():
        state["cpu_seconds"] = round(process_time() - start, 5)
        write(output, state)

    def emit(**event):
        state["events"].append(event | {"cpu_seconds": round(process_time() - start, 5)})
        save()

    def certificate(key, group, method):
        state.update(status="LEGAL_KEY", key=key, replay=checked(case, key),
                     rows_freed=sorted(group), method=method)
        save()

    def time_left():
        return min(end - awake(), pair_cpu - (process_time() - start))

    with ExitStack() as stack:
        if not root["root_consistent"]:
            state.update(status="PROVED_KEYLESS", method="unrestricted supplied prefix")
            return save()
        guess = first["guess"]
        stored = menus(manifest["menus"], first)
        while True:
            puzzle = RepairPuzzle(stack, case, root, guess, end, native)
            forced, singles, branches, diagnostics, triples = plan(puzzle, first, stored)
            if not forced:
                break
            moves = guess["T"].copy()
            for x, row in forced:
                moves[x] = row
                state["forced_rows"].append(x)
            guess = dict(guess, T=moves)
        state["ranking"] = diagnostics
        state["pair_count"] = len(branches)
        save()
        if not any(diagnostics["cores"]):
            witness = reset_witness(case, guess["T"], puzzle.pulled)
            if witness:
                return certificate(witness, (), "physical reset replay")
        for group, narrowed in singles:
            if group in concluded:
                continue
            seconds = min(SINGLE_BRANCH_SECONDS, time_left())
            if seconds < 2:
                break
            stop = awake() + seconds
            key, count = finite_witness(puzzle, group, narrowed, stored, stop)
            method, verdict = "finite narrowed rows", "SAT" if key else "NO_WITNESS"
            if not key and awake() < stop:
                verdict, key, _, method = puzzle.query_rows(puzzle.all_rows.difference(group), stop, timer)
            emit(arm="single-row" if group else "unchanged", freed=group,
                 verdict=verdict, method=method, enumerated_product=count)
            if key:
                return certificate(key, group, method)

        # Try the cheap finite branch of every ranked pair before a long SAT query.
        for category, _, group, narrowed, counts in branches:
            if group in concluded:
                continue
            if time_left() < 2:
                break
            key, count = finite_witness(puzzle, group, narrowed, stored, awake() + min(1, time_left()))
            if key:
                emit(arm="two-row-finite", freed=group, category=category, alternatives=counts,
                     verdict="SAT", enumerated_product=count)
                return certificate(key, group, "finite narrowed rows")
        # With three independent disagreements the two-row scope can fail.
        # Accept an extra row here only when its value is forced in that branch.
        for group in triples:
            if time_left() < 2:
                break
            narrowed, _ = puzzle.narrow(puzzle.all_rows.difference(group))
            if narrowed is None:
                continue
            fixed = []
            for x in group:
                values = options(masks_for(narrowed, x, case.n), case.n)
                if values is not None and len(values) == 1:
                    fixed.append((x, values[0]))
            if not fixed:
                continue
            x, forced = fixed[0]
            changed = guess["T"].copy()
            changed[x] = forced
            reduced = tuple(y for y in group if y != x)
            child = RepairPuzzle(stack, case, root, dict(guess, T=changed), end, native)
            narrowed, _ = child.narrow(child.all_rows.difference(reduced))
            if narrowed is None:
                continue
            key, count = finite_witness(child, reduced, narrowed, stored, awake() + min(2, time_left()))
            emit(arm="pair-with-forced-row", forced=x, freed=reduced, verdict="SAT" if key else "NO_WITNESS",
                 enumerated_product=count)
            if key:
                return certificate(key, group, "pair with one prefix-forced row")
        for category, _, group, _, counts in branches:
            if group in concluded:
                continue
            seconds = min(PAIR_BRANCH_SECONDS, time_left())
            if seconds < 2:
                break
            try:
                verdict, key, _, method = puzzle.query_rows(puzzle.all_rows.difference(group),
                                                             awake() + seconds, timer)
            except BranchTimeout:
                verdict, key, method = "TIME_CAP", None, "narrowed branch"
            emit(arm="two-row-exact", freed=group, category=category, alternatives=counts,
                 verdict=verdict, method=method)
            if key:
                return certificate(key, group, method)
    fallback = output.with_suffix(".fallback.json")
    emit(arm="exact-radius-and-unrestricted", verdict="START")
    sp1710_search.search(case, root, first | {"guess": guess}, "shuffle", end, timer, fallback, native)
    result = read(fallback)
    if result.get("key"):
        return certificate(result["key"], result["rows_freed"], "inherited exact fallback")
    state.update(status=result["status"], method="inherited exact fallback")
    save()
