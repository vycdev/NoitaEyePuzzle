"""Rank supplied-site row releases from exact contradictions on practice decks."""

from collections import Counter
from time import process_time

from ft1578_runtime import awake

MAX_CHANGES = 8
MAX_ALTERNATIVES = 8
BASELINE_SECONDS = 270
BRANCH_SECONDS = 65
MAX_EQUAL_MOVES = 8


def release_paths(packet, rows, common):
    """Score the same short signed paths as 1815, with reader sites supplied."""
    from sp1788_paths import pairs

    n, sites = packet["n"], packet["sites"]
    prefixes = [next((i for i, x in enumerate(crib) if x is None), len(crib))
                for crib in packet["crib"]]
    supplied = packet | {field: [line[:end] for line, end in zip(packet[field], prefixes, strict=True)]
                         for field in ("crib", "ciphertext")}
    forward = [[row.index(i) for i in range(n)] for row in rows]
    path_masks = dict.fromkeys(common, 0)
    conflicts, seen = set(), set()
    contradiction = 0
    immutable = dict(packet["moves"]).keys()
    for x, y, t, u, equal, _, hops in pairs(supplied):
        if len(hops) > 1 and (not equal or len(hops) > MAX_EQUAL_MOVES):
            continue
        relation = x, y, t % n, u % n, hops, equal
        if relation in seen:
            continue
        seen.add(relation)
        slot = (sites[x] + t) % n
        for row, clock, direction in hops:
            move = forward[row] if direction == 1 else rows[row]
            slot = (move[(slot - clock) % n] + clock) % n
        if (slot == (sites[y] + u) % n) != equal:
            dependencies = frozenset(row for row, _, _ in hops if row not in immutable)
            for row in dependencies & common:
                path_masks[row] |= 1 << contradiction
            contradiction += 1
            if dependencies <= common:
                conflicts.add(dependencies)
    return path_masks, conflicts


def rank_rows(common, conflicts, path_masks):
    scores = {row: paths.bit_count() for row, paths in path_masks.items()}
    frequency = Counter(row for core in conflicts for row in core)
    ordered = sorted(common, key=lambda row: (-frequency[row], -scores[row], row))
    return ordered, [dict(row=row, rank=i, conflicts=frequency[row], short_paths=scores[row])
                     for i, row in enumerate(ordered, 1)]


def minimum_release(conflicts, tried, order, limit, path_masks):
    """Minimize release size, then maximize distinct short contradictions removed."""
    tried = set(tried)
    cores = sorted(conflicts, key=lambda core: (len(core), tuple(sorted(core))))
    rank = {row: i for i, row in enumerate(order)}
    visited = set()
    best = None

    def visit(released, paths_removed):
        nonlocal best
        if released in visited:
            return
        visited.add(released)
        missed = [core for core in cores if not core & released]
        if not missed and released not in tried:
            candidate = (len(released), -paths_removed.bit_count(),
                         tuple(sorted(rank[row] for row in released)))
            if best is None or candidate < best:
                best = candidate
            return
        if len(released) >= min(limit, best[0] if best else limit):
            return
        next_rows = sorted(missed[0], key=rank.__getitem__) if missed else order
        for row in next_rows:
            if row not in released:
                visit(released | {row}, paths_removed | path_masks[row])

    visit(frozenset(), 0)
    if best is None:
        return None
    return frozenset(order[i] for i in best[2])


def initial_evidence(puzzle, common):
    from sp1710_search import initial_cores

    packet = puzzle.case.packet() | {"sites": list(puzzle.case.readers), "moves": puzzle.case.moves}
    path_masks, conflicts = release_paths(packet, puzzle.guess["T"], common)
    conflicts.update(core for core in initial_cores(puzzle) if core <= common)
    return path_masks, conflicts


def run(puzzle, common, end, timer, save):
    from rr1702_solver import BranchTimeout

    attempts, continued, pending, tried = [], [], [], []
    path_masks, conflicts = initial_evidence(puzzle, common)

    def publish(**fields):
        _, ranks = rank_rows(common, conflicts, path_masks)
        save(ranks=ranks, conflicts=sorted(map(sorted, conflicts), key=lambda core: (len(core), core)),
             attempts=attempts, continuations=continued, **fields)

    def query(released, seconds, journal):
        active = common - released
        started = process_time()
        record = dict(released=sorted(released), held=sorted(active), status="RUNNING")
        journal.append(record)
        publish(phase="exact ranked scope")
        try:
            verdict, key, _, method = puzzle.query_rows(active, min(end, awake() + seconds), timer)
        except BranchTimeout:
            verdict, key, method = "TIME_CAP", None, "exact reader deadline"
        record.update(status=verdict, method=method, cpu_seconds=round(process_time() - started, 6))
        if key:
            assert all(key["T"][row] == puzzle.guess["T"][row] for row in active)
        if verdict == "UNSAT":
            core = active
            # Segment contradictions are independently exact and cheap to recheck.
            # A failed deletion only keeps the original, proved assumption set.
            for row in sorted(active, reverse=True):
                if awake() >= end - 1:
                    break
                reduced = core - {row}
                narrowed, _ = puzzle.narrow(reduced)
                if narrowed is None:
                    core = reduced
            assert core <= active
            conflicts.add(core)
            record["proved_conflict"] = sorted(core)
        publish()
        return verdict, key

    publish(phase="ranked path evidence")
    for _ in range(MAX_ALTERNATIVES + (not conflicts)):
        if frozenset() in conflicts:
            return publish(status="UNSAT", global_unsat=True)
        if awake() >= end - 2:
            break
        order, _ = rank_rows(common, conflicts, path_masks)
        release = minimum_release(conflicts, tried, order, MAX_CHANGES, path_masks)
        if release is None:
            break
        verdict, key = query(release, BRANCH_SECONDS if release else BASELINE_SECONDS, attempts)
        if key:
            return publish(status="SAT", key=key, winning_release=sorted(release))
        if verdict == "TIME_CAP":
            # A timeout supplies no conflict. Retain the scope for continuation.
            tried.append(release)
            pending.append(release)

    for release in pending:
        if all(release & core for core in conflicts) and awake() < end - 2:
            verdict, key = query(release, end - awake(), continued)
            if key:
                return publish(status="SAT", key=key, winning_release=sorted(release))
            if verdict == "TIME_CAP":
                break
    if frozenset() in conflicts:
        return publish(status="UNSAT", global_unsat=True)
    publish(status="RANKED_BUDGET" if pending else "RANKED_SCOPES_EXHAUSTED", global_unsat=False)
