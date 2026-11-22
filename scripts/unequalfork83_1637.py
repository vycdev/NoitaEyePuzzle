"""Step 1637: certified shared-opening bounds with signed glyph arrows."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from itertools import combinations, permutations
import json
import random
import shutil
import sys
import time

import forkdifferences83_1633 as source
import pysat
from pysat.card import CardEnc, EncType
from pysat.solvers import Glucose4, Minisat22


ROOT = source.ROOT
OUT = ROOT / "results/unequalfork83_1637_20261122"
PUBLIC = ROOT / "results/forkdifferences83_1633_20261122/PUBLIC.json"
PRIOR_PANELS = (
    ROOT / "results/forkdifferences83_1633_20261122/PILOT.json",
    ROOT / "results/forkdifferences83_1633_20261122/CONFIRMATION.json",
    ROOT / "results/linkedfork83_1634_20261122/PILOT.json",
)
PRIOR_DISCOVERY = ROOT / "results/jointreturns83_1630_20261122/DISCOVERY.json"
STAGES = {"pilot": (1637000100, 4, 0, 3), "confirmation": (1637100100, 8, 2, 6)}
SOLVE_STAGES = ("precheck", *STAGES, "public", "audit")
LIMIT = 8
PRECHECK_SEED = 16370083
CONFLICTS = 80000
PROPAGATIONS = 12000000
PROOF_LINES = 100000
PROOF_BYTES = 16000000
CLOSEOUT_RESERVE = 120
DEADLINE = float("inf")


class Unresolved(Exception):
    """The frozen resource limit did not allow an exact verdict."""


def uptime():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def read(path):
    return json.loads(path.read_bytes())


def receipt(name):
    return read(OUT / f"{name.upper()}.json")


def write(name, value):
    with (OUT / f"{name.upper()}.json").open("x") as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write("\n")


def clock():
    return dict(utc=datetime.now(timezone.utc).isoformat(),
                awake_seconds=round(uptime() - receipt("start")["conservative_start_uptime_raw"], 6))


def check_clock():
    if uptime() >= DEADLINE:
        raise Unresolved("Measured awake solve/replay allowance exhausted")


def distance(a, b):
    return sum(x != y for x, y in zip(a, b, strict=True))


def projected_glyphs(n, left, right, schedule, signed):
    observed = set(left) | set(right)
    # One representative per post-fork forbidden arrow can preserve its original image.
    spare = min(n - len(observed), len(schedule) - 1) if signed else 0
    return sorted(observed | set(sorted(set(range(n)) - observed)[:spare]))


def blocks(left, right, schedule, signed):
    """Block zero is the reset map. Split after every nominated unequal read."""
    pairs = list(zip(left, right, strict=True))
    return [
        (dict(pairs[previous + 1:following]), pairs[following] if signed and following < len(pairs) else None)
        for previous, following in zip(schedule, (*schedule[1:], len(pairs)), strict=True)
    ]


def domains(glyphs, required, forbidden):
    free = frozenset(glyphs) - set(required.values())
    rows = [frozenset((required[x],)) if x in required else free for x in glyphs]
    if forbidden is not None:
        x, y = forbidden
        i = glyphs.index(x)
        rows[i] = rows[i] - {y}
    return rows


def verified_direct_exclusion(glyphs, left, right, schedule, signed, limit, domain_rows, counts):
    """Check simple domain contradictions and forced Hamming costs independently."""
    for block, rows in enumerate(domain_rows):
        if any(not row for row in rows):
            certificate = ("empty_row", block, next(i for i, row in enumerate(rows) if not row))
            break
    else:
        certificate = None
        if limit is not None:
            for i, j in combinations(range(len(domain_rows)), 2):
                mismatch = [k for k, (a, b) in enumerate(zip(domain_rows[i], domain_rows[j], strict=True))
                            if a.isdisjoint(b)]
                if len(mismatch) > (counts[j] - counts[i]) * limit:
                    certificate = ("forced_changes", counts[i], counts[j], mismatch)
                    break
    if certificate is None:
        return None

    def allowed(block, x, y):
        if block == 0:
            return x == y
        q = block - 1
        low = schedule[q] + 1
        high = schedule[q+1] if block < len(schedule) else len(left)
        if signed and high < len(left) and (x, y) == (left[high], right[high]):
            return False
        return all((x == left[t]) == (y == right[t]) for t in range(low, high))

    if certificate[0] == "empty_row":
        _, block, row = certificate
        assert all(not allowed(counts[block], glyphs[row], y) for y in glyphs)
    else:
        _, i, j, mismatch = certificate
        assert len(set(mismatch)) > (j-i) * limit
        assert all(not any(allowed(i, glyphs[k], y) and allowed(j, glyphs[k], y) for y in glyphs)
                   for k in mismatch)
    return certificate


def extend(glyphs, required, forbidden, reference):
    """Complete a partial bijection, preserving reference arrows where possible."""
    row = required.copy()
    free_images = set(glyphs) - set(row.values())
    for x, y in zip(glyphs, reference, strict=True):
        if x not in row and y in free_images and (x, y) != forbidden:
            row[x] = y
            free_images.remove(y)
    open_rows = [x for x in glyphs if x not in row]
    row.update(zip(open_rows, sorted(free_images), strict=True))
    if forbidden is not None and row[forbidden[0]] == forbidden[1]:
        x, y = forbidden
        choices = [a for a in open_rows if a != x] or [a for a in row if a != x and a not in required]
        if x in required or not choices:
            return None
        a = choices[0]
        row[x], row[a] = row[a], y
    return tuple(row[x] for x in glyphs)


def greedy(glyphs, constraints, budgets):
    for reverse in (False, True):
        maps = [tuple(glyphs)]
        for needed, forbidden in reversed(constraints) if reverse else constraints:
            row = extend(glyphs, needed, forbidden, maps[-1])
            if row is None:
                break
            maps.append(row)
        if len(maps) != len(constraints) + 1:
            continue
        if reverse:
            maps[1:] = reversed(maps[1:])
        if budgets is None or all(distance(a, b) <= cap for a, b, cap in zip(maps, maps[1:], budgets)):
            return maps
    return None


def link_formula(glyphs, domain_rows, budgets):
    """Encode complete permutations on the retained alphabet and adjacent jump ceilings."""
    clauses = []
    variables = []
    top = 0

    def at_most(literals, cap):
        nonlocal top
        if cap < 0:
            clauses.append([])
        elif cap < len(literals):
            enc = CardEnc.atmost(literals, bound=cap, top_id=top, encoding=EncType.seqcounter)
            clauses.extend(enc.clauses)
            top = max(top, enc.nv)

    for domains_at_time in domain_rows:
        rows = []
        columns = {g: [] for g in glyphs}
        for domain in domains_at_time:
            row = {}
            for y in sorted(domain):
                top += 1
                row[y] = top
                columns[y].append(top)
            rows.append(row)
        for literals in [list(row.values()) for row in rows] + list(columns.values()):
            clauses.append(literals)
            at_most(literals, 1)
        variables.append(rows)

    if budgets is not None:
        for a, b, cap in zip(variables, variables[1:], budgets):
            changed = []
            for before, after in zip(a, b, strict=True):
                if not before.keys() & after.keys():
                    cap -= 1
                elif len(before) == len(after) == 1:
                    continue
                else:
                    if len(before) > len(after):
                        before, after = after, before
                    top += 1
                    changed.append(top)
                    for image, literal in before.items():
                        clause = [-literal, top]
                        if image in after:
                            clause.append(after[image])
                        clauses.append(clause)
            at_most(changed, cap)
    return clauses, variables


def replay_rup(clauses, proof):
    """Independently check additions, ignoring deletions to keep a stronger database."""
    accepted = []
    highest = max((abs(x) for clause in clauses for x in clause), default=0)
    with Minisat22(bootstrap_with=clauses) as checker:
        for line in proof:
            check_clock()
            if line.startswith("d "):
                continue
            lits = [int(part) for part in line.split()]
            if not lits or lits[-1] != 0 or any(not 0 < abs(x) <= highest for x in lits[:-1]):
                raise ValueError("Malformed RUP line")
            parsed = lits[:-1]
            consistent, _ = checker.propagate(assumptions=[-x for x in parsed])
            if consistent:
                raise ValueError("Invalid RUP addition")
            accepted.append(line)
            if not parsed:
                return accepted
            checker.add_clause(parsed)
    raise ValueError("Proof did not reach the empty clause")


def solve_sat(clauses, trace=False):
    check_clock()
    with Glucose4(bootstrap_with=clauses, with_proof=trace) as solver:
        solver.conf_budget(CONFLICTS)
        solver.prop_budget(PROPAGATIONS)
        verdict = solver.solve_limited()
        check_clock()
        if verdict is None:
            raise Unresolved("SAT conflict or propagation allowance")
        if verdict:
            return solver.get_model(), None
        if not trace:
            return None, None
        trace_file = solver.prfile
        if trace_file.seek(0, 2) > PROOF_BYTES:
            raise Unresolved("Proof byte allowance")
        return None, solver.get_proof()


def certify(clauses):
    with Minisat22(bootstrap_with=clauses) as checker:
        consistent, _ = checker.propagate()
    if consistent:
        model, proof = solve_sat(clauses, trace=True)
        assert model is None and proof
    else:
        proof = ["0"]
    if len(proof) > PROOF_LINES:
        raise Unresolved("Proof line allowance")
    accepted = replay_rup(clauses, proof)
    result = dict(clauses=len(clauses), cnf_sha256=source.digest(clauses),
                  additions=len(accepted), rup_sha256=source.digest(accepted))
    if sum(map(len, accepted)) <= 512:
        result["rup"] = accepted
    return result


def verify_completion(n, left, right, schedule, completion, limit, signed):
    """Independently check all frames, including the map after the final read."""
    assert len(completion) == len(schedule) + 1
    identity = tuple(range(n))
    assert tuple(completion[0]) == identity
    assert all(tuple(sorted(row)) == identity for row in completion)
    block = 0
    for t, (x, y) in enumerate(zip(left, right, strict=True)):
        before = completion[block]
        if t in schedule:
            if signed:
                assert before[x] != y
            block += 1
            if limit is not None:
                assert distance(before, completion[block]) <= limit
        else:
            assert before[x] == y
    assert block == len(schedule)


def verify_linked(n, left, right, schedule, counts, completion, limit):
    identity = tuple(range(n))
    assert tuple(completion[0]) == identity
    assert all(tuple(sorted(row)) == identity for row in completion)
    expected = [0]
    for q, (i, j) in enumerate(zip(schedule, (*schedule[1:], len(left)), strict=True), 1):
        if i + 1 < j:
            expected.append(q)
    assert counts == expected and len(counts) == len(completion)
    maps = dict(zip(counts, completion, strict=True))
    for t, (x, y) in enumerate(zip(left, right, strict=True)):
        if t not in schedule:
            assert maps[sum(d < t for d in schedule)][x] == y
    if limit is not None:
        assert all(distance(maps[a], maps[b]) <= (b-a) * limit for a, b in zip(counts, counts[1:]))


def test_schedule(n, left, right, schedule, limit, signed, force_sat=False, collapsed=False):
    glyphs = projected_glyphs(n, left, right, schedule, signed)
    constraints = blocks(left, right, schedule, signed)
    selected = [(q, row) for q, row in enumerate(constraints, 1) if not collapsed or row[0]]
    counts = [0, *(q for q, _ in selected)]
    constraints = [row for _, row in selected]
    budgets = None if limit is None else [(b-a)*limit for a, b in zip(counts, counts[1:])]
    rows = [domains(glyphs, dict(zip(glyphs, glyphs, strict=True)), None)]
    rows += [domains(glyphs, needed, forbidden) for needed, forbidden in constraints]
    exclusion = None if force_sat else verified_direct_exclusion(
        glyphs, left, right, schedule, signed, limit, rows, counts)
    if exclusion is not None:
        return None, dict(direct=exclusion)
    projected = None if force_sat else greedy(glyphs, constraints, budgets)
    if projected is None:
        clauses, variables = link_formula(glyphs, rows, budgets)
        model, _ = solve_sat(clauses)
        if model is None:
            return None, dict(retained_glyphs=glyphs, rup_certificate=certify(clauses))
        active = {literal for literal in model if literal > 0}
        projected = [tuple(next(y for y, literal in row.items() if literal in active) for row in part)
                     for part in variables]

    complete = []
    for row in projected:
        full = list(range(n))
        for x, y in zip(glyphs, row, strict=True):
            full[x] = y
        complete.append(full)
    if collapsed:
        verify_linked(n, left, right, schedule, counts, complete, limit)
    else:
        verify_completion(n, left, right, schedule, complete, limit, signed)
    return complete, None


def direct_collapsed(left, right, schedule, limit):
    for q, (i, j) in enumerate(zip(schedule, (*schedule[1:], len(left)), strict=True), 1):
        arrows = list(zip(left[i+1:j], right[i+1:j], strict=True))
        if any((x == a) != (y == b) for (x, y), (a, b) in combinations(arrows, 2)):
            return False
        if limit is not None and len({g for x, y in arrows if x != y for g in (x, y)}) > q * limit:
            return False
    return True


def linked_reference(n, left, right, limit, intervals, starting_cost, timeline, retain):
    """Recompute the 1634 retained-run bound independently of the signed search."""
    exclusions = []
    unknown = []
    solution = None
    for cost in range(starting_cost, len(left)+1):
        if timeline is not None and cost == timeline["minimum"]:
            schedule = timeline["schedule"]
            counts = [0, *(q for q, (i, j) in enumerate(zip(schedule, (*schedule[1:], len(left)), strict=True), 1)
                           if i + 1 < j)]
            completion = [timeline["completion"][q] for q in counts]
            verify_linked(n, left, right, schedule, counts, completion, limit)
            solution = (cost, schedule, completion)
            break
        for later in combinations(range(1, len(left)), cost-1):
            check_clock()
            schedule = (0, *later)
            legal = all(row["allowed"] for row in source.truth_runs(intervals, len(left), schedule, limit / 2))
            assert legal == direct_collapsed(left, right, schedule, limit)
            if not legal:
                continue
            try:
                completion, proof = test_schedule(n, left, right, schedule, limit, False, collapsed=True)
            except Unresolved as exc:
                unknown.append(dict(schedule=schedule, reason=str(exc)))
                continue
            if completion is not None:
                solution = (cost, schedule, completion)
                break
            exclusions.append(dict(schedule=schedule, **proof))
        if solution is not None or unknown:
            break
    lower = [row for row in exclusions if solution is None or len(row["schedule"]) < solution[0]]
    result = dict(linked=solution[0] if solution else None, linked_unresolved=unknown if not solution else [],
                  linked_exclusions_sha256=source.digest(lower),
                  linked_exclusion_counts=dict(Counter("direct" if "direct" in row else "rup" for row in lower)))
    if solution is not None:
        result["linked_schedule"] = solution[1]
        if retain:
            result["linked_completion"] = solution[2]
    if retain:
        result["linked_exclusions"] = lower
    return result


def minimum(n, left, right, limit=LIMIT, retain=False):
    """Exhaust lower cardinalities and independently certify surviving completions."""
    check_clock()
    width = None if limit is None else limit / 2
    intervals = source.intervals(left, right)
    collapsed = source.minimum(intervals, len(left), width)
    independent = source.oracle(left, right, width)
    assert collapsed["minimum"] == independent[-1]["cost"]
    assert direct_collapsed(left, right, collapsed["witness"], limit)
    known = {"timeline": None, "signed": None}
    blocked = {"timeline": None, "signed": None}
    exclusions = {"timeline": [], "signed": []}
    layers = []
    for cost in range(1, len(left) + 1):
        layer = Counter(cost=cost)
        unknown = {"timeline": [], "signed": []}
        for later in combinations(range(1, len(left)), cost - 1):
            check_clock()
            schedule = (0, *later)
            if not any(known[k] is None and blocked[k] is None for k in known):
                break
            viable = all(row["allowed"] for row in source.truth_runs(intervals, len(left), schedule, width))
            assert viable == direct_collapsed(left, right, schedule, limit)
            if not viable:
                layer["collapsed_excluded"] += 1
                continue
            baseline = None
            baseline_failed = False
            if known["timeline"] is None and blocked["timeline"] is None:
                try:
                    baseline, why = test_schedule(n, left, right, schedule, limit, False)
                except Unresolved as exc:
                    unknown["timeline"].append(dict(schedule=schedule, reason=str(exc)))
                else:
                    if baseline is None:
                        baseline_failed = True
                        exclusions["timeline"].append(dict(schedule=schedule, **why))
                        layer["timeline_excluded"] += 1
                    else:
                        known["timeline"] = dict(minimum=cost, schedule=schedule, completion=baseline)
            if known["signed"] is not None or blocked["signed"] is not None or baseline_failed:
                continue
            try:
                if baseline is not None and all(baseline[q][left[t]] != right[t] for q, t in enumerate(schedule)):
                    verify_completion(n, left, right, schedule, baseline, limit, True)
                    completion, why = baseline, None
                else:
                    completion, why = test_schedule(n, left, right, schedule, limit, True)
            except Unresolved as exc:
                unknown["signed"].append(dict(schedule=schedule, reason=str(exc)))
            else:
                if completion is None:
                    exclusions["signed"].append(dict(schedule=schedule, **why))
                    layer["signed_excluded"] += 1
                else:
                    known["signed"] = dict(minimum=cost, schedule=schedule, completion=completion)
                    if known["timeline"] is None and blocked["timeline"] is None:
                        # Signed feasibility also certifies timeline feasibility at this cardinality.
                        known["timeline"] = dict(minimum=cost, schedule=schedule, completion=completion)
        for arm, entries in unknown.items():
            if entries:
                layer[f"{arm}_unresolved"] = len(entries)
                if known[arm] is None and blocked[arm] is None:
                    blocked[arm] = dict(cost=cost, schedules=entries)
        layers.append(dict(layer))
        if all(known[k] is not None or blocked[k] is not None for k in known):
            break

    result = dict(collapsed=collapsed["minimum"], checked_layers=layers)
    if retain:
        result["collapsed_verification"] = independent
    for arm, solution in known.items():
        lower_exclusions = [row for row in exclusions[arm]
                            if solution is None or len(row["schedule"]) < solution["minimum"]]
        result[arm] = solution["minimum"] if solution is not None else None
        result[f"{arm}_blocked"] = blocked[arm]
        result[f"{arm}_exclusion_counts"] = dict(Counter(
            "direct" if "direct" in row else "rup" for row in lower_exclusions))
        result[f"{arm}_exclusions_sha256"] = source.digest(lower_exclusions)
        if solution is not None:
            result[f"{arm}_schedule"] = solution["schedule"]
            if retain:
                result[f"{arm}_completion"] = solution["completion"]
            else:
                result[f"{arm}_completion_sha256"] = source.digest(solution["completion"])
        if retain:
            result[f"{arm}_exclusions"] = lower_exclusions
    b, s = result["timeline"], result["signed"]
    if b is not None and s is not None:
        assert collapsed["minimum"] <= b <= s
        result["increase"] = s - b
    else:
        result["increase"] = None
    if limit is not None:
        result.update(linked_reference(n, left, right, limit, intervals, collapsed["minimum"],
                                       known["timeline"], retain))
        assert result["linked"] is None or result["linked"] >= collapsed["minimum"]
        assert b is None or result["linked"] is None or result["linked"] <= b
    return result


def oracle_tiny(maps, distances, left, right, schedule, limit, signed):
    """Enumerate full original-deck paths with direct pre-read tests."""
    reachable = {0}
    for t, (x, y) in enumerate(zip(left, right, strict=True)):
        if t in schedule:
            kept = [i for i in reachable if not signed or maps[i][x] != y]
            reachable = {j for j in range(len(maps)) if any(
                limit is None or distances[i][j] <= limit for i in kept)}
        else:
            reachable = {i for i in reachable if maps[i][x] == y}
        if not reachable:
            return False
    return True


def physical_truth(words, glyphs, paths, fork, stop, limit):
    left, right = [row[fork:stop] for row in glyphs]
    n = len(paths[0][fork])
    assert words[0][:fork] == words[1][:fork] and left[0] != right[0]
    assert paths[0][fork] == paths[1][fork]
    maps = [source.relative(paths[0][t], paths[1][t]) for t in range(fork, stop + 1)]
    diffs, trajectory = [], [maps[0]]
    coverage = Counter()
    for i, (x, y) in enumerate(zip(left, right, strict=True)):
        before, after = maps[i:i+2]
        equal = words[0][fork+i] == words[1][fork+i]
        assert (before[x] == y) == equal
        if equal:
            assert before == after
        else:
            diffs.append(i)
            trajectory.append(after)
            coverage["unequal_same_glyph" if x == y else "unequal_different_glyph"] += 1
        if limit is not None:
            assert distance(before, after) <= limit
    assert diffs[0] == 0
    coverage["with_consecutive_unequal"] = int(any(a+1 == b for a, b in zip(diffs, diffs[1:])))
    coverage["with_final_unequal"] = int(diffs[-1] == len(left)-1)
    verify_completion(n, left, right, diffs, trajectory, limit, False)
    verify_completion(n, left, right, diffs, trajectory, limit, True)
    return left, right, diffs, coverage


def precheck():
    rng = random.Random(PRECHECK_SEED)
    counts = Counter()
    physical = Counter()
    for n in (3, 4, 5):
        maps = list(permutations(range(n)))
        distances = [[distance(a, b) for b in maps] for a in maps]
        for name in range(n):
            deleted = [tuple(row[name] if y == name else y for x, y in enumerate(row) if x != name)
                       for row in maps]
            for i, a in enumerate(deleted):
                for j, b in enumerate(deleted):
                    assert distance(a, b) <= distances[i][j]
                    counts["deletion_distance_checks"] += 1
        for window in range(20):
            limit = (1, 2, 3, 4, 8, None)[window % 6]
            left = [rng.randrange(n) for _ in range(6)]
            right = [(left[0]+1) % n, *(rng.randrange(n) for _ in range(5))]
            minima = [len(left), len(left)]
            for count in range(1, len(left)+1):
                for later in combinations(range(1, len(left)), count-1):
                    check_clock()
                    schedule = (0, *later)
                    collapsed = direct_collapsed(left, right, schedule, limit)
                    for signed in (False, True):
                        expected = oracle_tiny(maps, distances, left, right, schedule, limit, signed)
                        actual = False
                        if collapsed:
                            force_sat = (counts["schedule_verdicts"] + window) % 7 == 0
                            completion, reason = test_schedule(n, left, right, schedule, limit, signed, force_sat)
                            actual = completion is not None
                            counts["forced_sat_calls"] += force_sat
                            counts["tiny_rup_refutations"] += int(reason is not None and "rup_certificate" in reason)
                        assert actual == expected
                        if expected:
                            minima[signed] = min(minima[signed], count)
                        counts["schedule_verdicts"] += 1
            actual = minimum(n, left, right, limit)
            assert [actual["timeline"], actual["signed"]] == minima
            counts["minimum_verdicts"] += 2

    # Deleting the spare glyph 2 would force both observed glyphs fixed.
    # Keeping it permits the signed read while retaining the required fixed 1.
    left, right, schedule = [0, 1, 0], [1, 1, 0], (0, 2)
    completion, _ = test_schedule(3, left, right, schedule, 2, True)
    assert completion is not None and completion[1] == [2, 1, 0]
    maps = list(permutations(range(2)))
    assert not oracle_tiny(maps, [[distance(a, b) for b in maps] for a in maps],
                           left, right, schedule, 2, True)
    spare_witness = dict(left=left, right=right, schedule=schedule, completion=completion)

    for n, readers in ((4, (0, 2)), (5, (0, 2)), (6, (0, 3))):
        for width in (2, n):
            rows = [[row for row in permutations(range(n)) if row[(r-1) % n] not in readers
                     and distance(row, range(n)) <= width] for r in readers]
            for _ in range(40):
                check_clock()
                key = [rng.choice(choices) for choices in rows]
                base = [rng.randrange(len(readers)) for _ in range(2)]
                words = [base + [a, *(rng.randrange(len(readers)) for _ in range(6))] for a in (0, 1)]
                reset = rng.sample(range(n), n)
                glyphs = source.encode(words, reset, key, readers)
                paths = source.physical_replay(words, glyphs, reset, key, readers, width)
                left, right, diffs, covered = physical_truth(words, glyphs, paths, 2, 9, 2*width)
                completion, _ = test_schedule(n, left, right, diffs, 2*width, True)
                assert completion is not None
                physical.update(covered)
                physical.update(window_pairs=1, replayed_emissions=18)
    assert all(physical[k] > 0 for k in ("with_consecutive_unequal", "with_final_unequal",
                                         "unequal_same_glyph", "unequal_different_glyph"))

    # W4 same-timeline witness with separated repeats, so neither row doubles.
    # Offsets 1 and 3 have the same ordered glyph pair on the same pre-read map.
    left = [76, 0, 2, 0, *range(20, 32)]
    right = [78, 1, 3, 1, *range(20, 32)]
    schedule = (0, 3)
    assert len(left) == source.HORIZON
    assert all(a != b for row in (left, right) for a, b in zip(row, row[1:]))
    baseline, _ = test_schedule(source.N, left, right, schedule, LIMIT, False)
    assert baseline is not None
    independently_constructed = [list(range(source.N)) for _ in range(3)]
    independently_constructed[1][:4] = independently_constructed[2][:4] = [1, 0, 3, 2]
    verify_completion(source.N, left, right, schedule, independently_constructed, LIMIT, False)
    signed, proof = test_schedule(source.N, left, right, schedule, LIMIT, True, force_sat=True)
    assert signed is None and proof["rup_certificate"]["additions"] >= 1
    assert (left[1], right[1]) == (left[3], right[3]) and 1 not in schedule and 2 not in schedule
    witness = dict(left=left, right=right, schedule=schedule, baseline_completion=independently_constructed,
                   signed_proof=proof, repeated_arrow_positions=[1, 3],
                   minima=minimum(source.N, left, right, retain=True))
    try:
        replay_rup([[1, 2]], ["0"])
    except ValueError:
        counts["false_proofs_rejected"] += 1
    else:
        raise AssertionError("Independent proof checker accepted a false exclusion")
    nonunit = [[1, 2], [-1, 2], [1, -2], [-1, -2]]
    assert certify(nonunit)["additions"] > 1
    counts["nonunit_proofs_checked"] += 1
    return dict(counts=dict(counts), physical=dict(physical), spare_glyph_witness=spare_witness,
                strict_schedule_witness=witness)


def prior_intervals():
    prior = {}
    for path in PRIOR_PANELS:
        result = read(path)["data"]
        for language in result["languages"].values():
            for case in language["cases"]:
                prior.setdefault(case["book"], []).append(case["root_offsets"])
    # Also reserve a full root length at every earlier step 1630 discovery offset.
    for case in read(PRIOR_DISCOVERY)["pairs"]:
        for offset in case["source_offsets"]:
            prior.setdefault(case["book"], []).append([offset, offset + max(source.LENGTHS)])
    return prior


def freeze():
    prior = prior_intervals()
    planned = {}
    corpus = {language: [source.read_book(record) for record in records] for language, records in source.BOOKS.items()}
    for phase, (base, count, first_span, _) in STAGES.items():
        planned[phase] = []
        for lang_idx, (language, books) in enumerate(corpus.items()):
            for case in range(count):
                span = first_span+case//2
                seed = base + 1000*lang_idx + case
                book, prose = books[case % 2]
                low, high = (len(prose)*i//6 for i in (span, span+1))
                a = random.Random(seed).randrange(low, high-max(source.LENGTHS)+1)
                b = a + max(source.LENGTHS)
                assert not any(a < e and s < b for s, e in prior[book])
                prior[book].append([a, b])
                planned[phase].append(dict(language=language, index=case, span=span, seed=seed, book=book,
                                           root_offsets=[a, b]))
    pins = [ROOT / "scripts/unequalfork83_1637.py", ROOT / "scripts/forkdifferences83_1633.py",
            OUT / "PROTOCOL.md", *PRIOR_PANELS, PRIOR_DISCOVERY]
    pin_books = {language: [dict(book=record[1], **source.pin(source.BOOK_DIR / record[0])) for record in records]
                 for language, records in source.BOOKS.items()}
    return dict(pins=[source.pin(path) for path in pins], books=pin_books, python=sys.version,
                pysat=pysat.__version__, planned=planned, phases=STAGES, precheck_seed=PRECHECK_SEED,
                solver=dict(conflicts=CONFLICTS, propagations=PROPAGATIONS, proof_lines=PROOF_LINES,
                            proof_bytes=PROOF_BYTES, total_awake=1500, workers=1),
                positions=source.REPRESENTATIVES, horizon=source.HORIZON, lengths=source.LENGTHS,
                readers=source.READERS, public_path=str(PUBLIC.relative_to(ROOT)), public_opened=False)


def packet(words, reset, seed, arm):
    check_clock()
    physical_width = 4 if arm == "W4" else None
    truth_limit = LIMIT if physical_width is not None else None
    key, attempts = source.moves(arm, seed)
    glyphs = source.encode(words, reset, key, source.READERS)
    source.geometry(glyphs, True)
    paths = source.physical_replay(words, glyphs, reset, key, source.READERS, physical_width)
    windows = []
    for i, j, fork in source.REPRESENTATIVES:
        left, right, schedule, coverage = physical_truth(
            [words[i], words[j]], [glyphs[i], glyphs[j]], [paths[i], paths[j]],
            fork, fork+source.HORIZON, truth_limit)
        truth, _ = test_schedule(source.N, left, right, schedule, truth_limit, True)
        assert truth is not None
        optimum = minimum(source.N, left, right)
        if arm == "W4" and optimum["signed"] is not None:
            assert optimum["signed"] <= len(schedule)
        windows.append(dict(truth_differences=schedule, truth_limit=truth_limit, truth_survived=True,
                            truth_completion_sha256=source.digest(truth), physical_coverage=dict(coverage),
                            **optimum))
    complete = all(window["increase"] is not None for window in windows)
    score = sum(window["increase"] for window in windows) if complete else None
    return dict(key_sha256=source.digest(key), glyphs_sha256=source.digest(glyphs),
                emissions=sum(map(len, glyphs)), maximum_row_draws=attempts, windows=windows, score=score)


def panel(phase):
    _, count, _, required = STAGES[phase]
    planned = receipt("freeze")["data"]["planned"][phase]
    results = {}
    for language, records in source.BOOKS.items():
        books = [source.read_book(record) for record in records]
        cases = []
        for row in planned:
            if row["language"] != language:
                continue
            check_clock()
            book, prose = books[row["index"] % 2]
            words, reset, offsets = source.material(prose, row["seed"], row["span"])
            assert book == row["book"] and list(offsets) == row["root_offsets"]
            w4, free = [packet(words, reset, row["seed"], arm) for arm in ("W4", "FREE")]
            assert [w["truth_differences"] for w in w4["windows"]] == [w["truth_differences"] for w in free["windows"]]
            delta = free["score"] - w4["score"] if None not in (free["score"], w4["score"]) else None
            cases.append(dict(**row, text_sha256=source.digest(words), reset_sha256=source.digest(reset),
                              W4=w4, FREE=free, paired_increment=delta))
        assert len(cases) == count
        complete = all(case["paired_increment"] is not None for case in cases)
        wins = sum(case["paired_increment"] is not None and case["paired_increment"] > 0 for case in cases)
        ranges = {}
        if complete:
            for arm in ("W4", "FREE"):
                scores = [case[arm]["score"] for case in cases]
                ranges[arm] = [min(scores), max(scores)]
        results[language] = dict(cases=cases, complete=complete, wins=wins, required=required, ranges=ranges,
                                 qualifies=complete and wins >= required)
    return dict(phase=phase, languages=results, gate=all(row["qualifies"] for row in results.values()))


def public():
    confirmation = receipt("confirmation")["data"]
    assert receipt("pilot")["data"]["gate"] and confirmation["gate"]
    stored = read(PUBLIC)["data"]["windows"]  # The only permitted access to the saved public glyphs.
    windows = []
    agreements = 0
    for window, (i, j, fork), collapsed in zip(stored, source.REPRESENTATIVES, (3, 3, 3, 3, 2), strict=True):
        left, right = window["left"], window["right"]
        assert len(left) == len(right) == source.HORIZON
        assert all(type(g) is int and 0 <= g < source.N for row in (left, right) for g in row)
        assert window["bodies"] == [source.NAMES[i], source.NAMES[j]] and window["fork"] == fork
        agreements += sum(x == y for x, y in zip(left, right, strict=True))
        result = minimum(source.N, left, right, retain=True)
        assert result["collapsed"] == collapsed
        windows.append(dict(bodies=window["bodies"], fork=fork, positions=list(range(fork, fork+source.HORIZON)),
                            left=left, right=right, **result))
    assert agreements == 12
    complete = all(None not in (window["linked"], window["timeline"], window["signed"]) for window in windows)
    score = sum(window["increase"] for window in windows) if complete else None
    maxima = {lang: {arm: interval[1] for arm, interval in row["ranges"].items()}
              for lang, row in confirmation["languages"].items()}
    handoff = score is not None and score > 0 and all(score > cap for row in maxima.values() for cap in row.values())
    return dict(windows=windows, agreements=agreements, complete=complete, score=score,
                confirmation_maxima=maxima, handoff=handoff)


def verify_panel_receipt(phase):
    data = receipt(phase)["data"]
    collect = Counter()
    for lang in data["languages"].values():
        wins = 0
        for case in lang["cases"]:
            scores = []
            for arm in ("W4", "FREE"):
                packet = case[arm]
                scores.append(packet["score"])
                collect["packets"] += 1
                collect["emissions"] += packet["emissions"]
                increases = []
                for window in packet["windows"]:
                    assert window["truth_survived"]
                    collect[f"{arm}_truths"] += 1
                    b, s = window["timeline"], window["signed"]
                    if b is not None and s is not None:
                        assert window["increase"] == s-b >= 0
                        increases.append(s-b)
                        collect[f"{arm}_complete_minima"] += 1
                        collect[f"{arm}_minimum_increases"] += int(s>b)
                    if window["linked"] is not None:
                        collect["linked_minima"] += 1
                        if b is not None:
                            assert window["collapsed"] <= window["linked"] <= b
                            collect["linked_to_timeline_increases"] += int(b > window["linked"])
                            collect["collapsed_to_linked_increases"] += int(window["linked"] > window["collapsed"])
                    for comparator in ("linked", "timeline", "signed"):
                        for kind, count in window[f"{comparator}_exclusion_counts"].items():
                            collect[f"{comparator}_{kind}_exclusions"] += count
                assert packet["score"] == (sum(increases) if len(increases) == len(packet["windows"]) else None)
            expected = scores[1] - scores[0] if None not in scores else None
            assert expected == case["paired_increment"]
            wins += expected is not None and expected > 0
        assert wins == lang["wins"]
    return dict(collect)


def audit():
    phases = {}
    for phase in STAGES:
        if (OUT / f"{phase.upper()}.json").exists():
            phases[phase] = verify_panel_receipt(phase)
    return dict(panels=phases, public_source_reopened=False)


def start_stage(stage):
    global DEADLINE
    hard = receipt("start")
    before = clock()
    absolute = hard["conservative_start_uptime_raw"] + hard["hard_awake_seconds"]
    DEADLINE = absolute - CLOSEOUT_RESERVE
    if stage == "closeout":
        DEADLINE = absolute
    if stage in SOLVE_STAGES:
        used = sum(receipt(other)["elapsed_awake_seconds"] for other in SOLVE_STAGES
                   if (OUT / f"{other.upper()}.json").exists())
        DEADLINE = min(DEADLINE, uptime() + hard["solve_replay_awake_seconds"] - used)
    check_clock()
    before["disk_free_bytes"] = shutil.disk_usage(ROOT).free
    write(f"{stage}_start", before)
    return before


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = dict(freeze=freeze, precheck=precheck, pilot=lambda: panel("pilot"),
                  confirmation=lambda: panel("confirmation"), public=public, audit=audit)
    parser.add_argument("stage", choices=stages)
    stage = parser.parse_args().stage
    if stage == "precheck":
        assert receipt("freeze")["status"] == "complete"
    if stage == "pilot":
        assert receipt("precheck")["status"] == "complete"
        for pin in receipt("freeze")["data"]["pins"]:
            assert source.pin(ROOT / pin["path"]) == pin
    if stage in ("confirmation", "public"):
        assert receipt("pilot")["data"]["gate"]
    if stage == "public":
        assert receipt("confirmation")["data"]["gate"]
    before = start_stage(stage)
    cpu = time.process_time()
    try:
        data = stages[stage]()
        check_clock()
    except Unresolved as exc:
        status, data = "unresolved", dict(reason=str(exc))
    else:
        status = "complete"
    after = clock()
    elapsed = round(after["awake_seconds"] - before["awake_seconds"], 6)
    write(stage, dict(status=status, before=before, after=after, elapsed_awake_seconds=elapsed,
                      worker_cpu_seconds=round(time.process_time()-cpu, 6), data=data))
    print(stage, status, elapsed, "awake seconds")
    if "gate" in data:
        print("gate", data["gate"], {lang: (row["wins"], row["required"], row["complete"])
                                     for lang, row in data["languages"].items()})
    if status != "complete":
        print(data["reason"])
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
