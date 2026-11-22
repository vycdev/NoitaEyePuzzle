"""Step 1634: link the relative glyph maps after a shared puzzle opening."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from itertools import combinations, permutations
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

import forkdifferences83_1633 as previous
import pysat
from pysat.card import CardEnc, EncType
from pysat.formula import CNF
from pysat.solvers import Glucose4, Minisat22

ROOT = previous.ROOT
OUT = ROOT / "results/linkedfork83_1634_20261122"
SOURCE = "60325c654:results/forkdifferences83_1633_20261122/PUBLIC.json"
STAGES = {"pilot": (1634000000, 4, 0, 3), "confirmation": (1634100000, 8, 2, 6)}
SOLVE_STAGES = ("precheck", *STAGES, "public")
PRECHECK_SEED = 16340083
CHANGE_LIMIT = 8
CONFLICT_LIMIT = 20000
PROPAGATION_LIMIT = 2000000
PROOF_LINE_LIMIT = 50000
INLINE_PROOF_BYTES = 2048
CLOSEOUT_RESERVE = 120
DEADLINE = float("inf")


class Unresolved(Exception):
    """A fixed resource limit prevented a certified verdict."""


def uptime():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def read(name):
    return json.loads((OUT / f"{name}.json").read_text())


def write(name, value):
    with (OUT / f"{name}.json").open("x") as out:
        json.dump(value, out, indent=2, sort_keys=True)
        out.write("\n")


def clock():
    start = read("START")
    return dict(utc=datetime.now(timezone.utc).isoformat(),
                awake_seconds=round(uptime() - start["conservative_start_uptime_raw"], 6))


def check_clock():
    if uptime() >= DEADLINE:
        raise Unresolved("Measured awake solve/replay allowance exhausted")


def retained_runs(left, right, schedule):
    """Store nonempty arrow runs and their count of already applied unequal updates."""
    runs = []
    for count, (start, stop) in enumerate(zip(schedule, (*schedule[1:], len(left)), strict=True), 1):
        if start + 1 < stop:
            runs.append((count, dict(zip(left[start + 1:stop], right[start + 1:stop], strict=True))))
    return runs


def extend(required, reference):
    """Keep every reference arrow compatible with the required partial bijection."""
    made = dict(required)
    used = set(made.values())
    for glyph, image in enumerate(reference):
        if glyph not in made and image not in used:
            made[glyph] = image
            used.add(image)
    free_glyphs = [g for g in range(len(reference)) if g not in made]
    free_images = [g for g in range(len(reference)) if g not in used]
    made.update(zip(free_glyphs, free_images, strict=True))
    return tuple(made[g] for g in range(len(reference)))


def distance(first, second):
    return sum(a != b for a, b in zip(first, second, strict=True))


def fits(identity, maps, budgets):
    return all(distance(first, second) <= cap for first, second, cap in
               zip((identity, *maps[:-1]), maps, budgets))


def greedy_maps(identity, partials, budgets):
    first = []
    prior = identity
    for partial in partials:
        prior = extend(partial, prior)
        first.append(prior)
    if fits(identity, first, budgets):
        return first
    second = []
    prior = identity
    for partial in reversed(partials):
        prior = extend(partial, prior)
        second.append(prior)
    second.reverse()
    if fits(identity, second, budgets):
        return second
    return None


def link_formula(n, partials, budgets):
    """Exact permutation encoding on the glyphs retained in observation arrows."""
    cnf = CNF()
    variables = []
    top = 0

    def at_most(literals, bound):
        nonlocal top
        if bound < 0:
            cnf.append([])
        elif bound < len(literals):
            encoded = CardEnc.atmost(literals, bound=bound, top_id=top, encoding=EncType.seqcounter)
            cnf.extend(encoded.clauses)
            top = max(top, encoded.nv)

    for partial in partials:
        unused = sorted(set(range(n)) - set(partial.values()))
        rows = []
        columns = [[] for _ in range(n)]
        for glyph in range(n):
            row = {}
            for image in [partial[glyph]] if glyph in partial else unused:
                top += 1
                row[image] = top
                columns[image].append(top)
            rows.append(row)
        for literals in [list(row.values()) for row in rows] + columns:
            cnf.append(literals)
            at_most(literals, 1)
        variables.append(rows)

    reset_changes = [-row[glyph] for glyph, row in enumerate(variables[0]) if glyph in row]
    at_most(reset_changes, budgets[0] - (n - len(reset_changes)))
    for first, second, budget in zip(variables[:-1], variables[1:], budgets[1:], strict=True):
        changes = []
        for before, after in zip(first, second, strict=True):
            common = before.keys() & after.keys()
            if not common:
                budget -= 1
            elif len(before) == len(after) == 1:
                continue
            else:
                top += 1
                changes.append(top)
                for image, literal in before.items():
                    implication = [-literal, top]
                    if image in after:
                        implication.append(after[image])
                    cnf.append(implication)
        at_most(changes, budget)
    return cnf.clauses, variables


def replay_rup(clauses, proof):
    """Check all RUP additions by unit propagation without SAT search."""
    additions = []
    max_var = max((abs(lit) for clause in clauses for lit in clause), default=0)
    with Minisat22(bootstrap_with=clauses) as checker:
        for line in proof:
            check_clock()
            if line.startswith("d "):
                # Keeping previous clauses preserves every unit refutation.
                continue
            parsed = [int(item) for item in line.split()]
            if not parsed or parsed[-1] != 0 or any(not 0 < abs(lit) <= max_var for lit in parsed[:-1]):
                raise ValueError("Malformed linked exclusion proof")
            clause = parsed[:-1]
            consistent, _ = checker.propagate(assumptions=[-literal for literal in clause])
            if consistent:
                raise ValueError("Linked exclusion failed independent RUP verification")
            additions.append(line)
            if not clause:
                break
            checker.add_clause(clause)
    if not additions or additions[-1] != "0":
        raise ValueError("Linked exclusion lacks a checked empty clause")
    return additions


def solve_sat(clauses, trace=False):
    with Glucose4(bootstrap_with=clauses, with_proof=trace) as solver:
        solver.conf_budget(CONFLICT_LIMIT)
        solver.prop_budget(PROPAGATION_LIMIT)
        verdict = solver.solve_limited()
        if verdict is None:
            raise Unresolved("SAT conflict or propagation cap reached")
        check_clock()
        if verdict:
            return solver.get_model(), None
        return None, solver.get_proof() if trace else None


def certify_exclusion(clauses):
    with Minisat22(bootstrap_with=clauses) as checker:
        consistent, _ = checker.propagate()
    proof = ["0"]
    if consistent:
        model, proof = solve_sat(clauses, trace=True)
        assert model is None and proof
    if len(proof) > PROOF_LINE_LIMIT:
        raise Unresolved("Independent proof replay line cap reached")
    verified = replay_rup(clauses, proof)
    result = dict(clauses=len(clauses), cnf_sha256=previous.digest(clauses), additions=len(verified),
                  rup_sha256=previous.digest(verified))
    if sum(map(len, verified)) <= INLINE_PROOF_BYTES:
        result["rup"] = verified
    return result


def sat_maps(n, partials, budgets):
    check_clock()
    clauses, variables = link_formula(n, partials, budgets)
    model, _ = solve_sat(clauses)
    if model is None:
        return None, certify_exclusion(clauses)
    true_variables = set(lit for lit in model if lit > 0)
    maps = [tuple(next(image for image, var in row.items() if var in true_variables)
                  for row in rows) for rows in variables]
    return maps, None


def verify_completion(n, left, right, schedule, completion, limit):
    """Check complete 83-card maps against raw emissions and update timing."""
    previous_map = list(range(n))
    updates_before = 0
    updates_at_map = 0
    run_map = None
    maps = iter(completion)
    for position, (x, y) in enumerate(zip(left, right, strict=True)):
        if position in schedule:
            updates_before += 1
            run_map = None
        else:
            if run_map is None:
                used, run_map = next(maps)
                assert used == updates_before and sorted(run_map) == list(range(n))
                assert distance(previous_map, run_map) <= min(n, limit * (used - updates_at_map))
                previous_map, updates_at_map = run_map, used
            assert run_map[x] == y
    assert next(maps, None) is None


def link_schedule(n, left, right, schedule, limit, force_sat=False):
    """Decide a schedule already admitted by the Step 1633 run checks."""
    runs = retained_runs(left, right, schedule)
    if not runs:
        return [], None
    glyphs = sorted({g for _, arrows in runs for pair in arrows.items() for g in pair})
    indices = {glyph: i for i, glyph in enumerate(glyphs)}
    partials = [{indices[x]: indices[y] for x, y in arrows.items()} for _, arrows in runs]
    counts = [count for count, _ in runs]
    budgets = [min(n, limit * (b - a)) for a, b in zip([0, *counts[:-1]], counts, strict=True)]
    identity = tuple(range(len(glyphs)))
    maps = None if force_sat else greedy_maps(identity, partials, budgets)
    if maps is None:
        maps, proof = sat_maps(len(glyphs), partials, budgets)
        if proof is not None:
            return None, proof
    completion = []
    for used, row in zip(counts, maps, strict=True):
        full = list(range(n))
        for i, j in enumerate(row):
            full[glyphs[i]] = glyphs[j]
        completion.append((used, full))
    verify_completion(n, left, right, schedule, completion, limit)
    return completion, None


def independent_baseline(left, right, schedule, limit):
    """Direct pairwise branch check, separate from the interval DP."""
    end = len(left)
    for count, (first, last) in enumerate(zip(schedule, (*schedule[1:], end), strict=True), 1):
        arrows = list(zip(left[first + 1:last], right[first + 1:last], strict=True))
        if any((x == a) != (y == b) for (x, y), (a, b) in combinations(arrows, 2)):
            return False
        moved = {g for x, y in arrows if x != y for g in (x, y)}
        if limit is not None and len(moved) > limit * count:
            return False
    return True


def minimum(n, left, right, limit=CHANGE_LIMIT):
    scores = previous.intervals(left, right)
    width = limit / 2
    baseline = previous.minimum(scores, len(left), width)["minimum"]
    layers = []
    exclusions = []
    for cost in range(1, len(left) + 1):
        layer = dict(cost=cost, baseline_excluded=0, linked_excluded=0)
        for later in combinations(range(1, len(left)), cost - 1):
            check_clock()
            schedule = (0, *later)
            allowed = all(row["allowed"] for row in previous.truth_runs(scores, len(left), schedule, width))
            assert allowed == independent_baseline(left, right, schedule, limit)
            if not allowed:
                layer["baseline_excluded"] += 1
                continue
            assert cost >= baseline
            completion, proof = link_schedule(n, left, right, schedule, limit)
            if proof is not None:
                exclusions.append(dict(schedule=schedule, **proof))
                layer["linked_excluded"] += 1
                continue
            return dict(baseline=baseline, linked=cost, increase=cost - baseline, schedule=schedule,
                        completion=completion, checked_layers=[*layers, layer], exclusions=exclusions)
        layers.append(layer)
    raise AssertionError("The all-unequal schedule always survives")


def tiny_schedule(maps, distances, left, right, schedule, limit):
    """Oracle uses every permutation on the original deck, including unused glyphs."""
    candidates = {0}  # Permutations start with the identity.
    jump = 0
    for t, (x, y) in enumerate(zip(left, right, strict=True)):
        if t in schedule:
            jump += limit
        else:
            candidates = {j for j, row in enumerate(maps) if row[x] == y and
                          any(distances[i][j] <= jump for i in candidates)}
            jump = 0
            if not candidates:
                return False
    return True


def remove_glyph(row, deleted):
    """Delete a glyph from a permutation cycle without renumbering its other glyphs."""
    return tuple(row[deleted] if image == deleted else image
                 for glyph, image in enumerate(row) if glyph != deleted)


def physical_truth(words, glyphs, paths, fork, limit):
    """Check every adjacent physical map, plus retained links on a W4 truth."""
    left, right = [row[fork:fork + previous.HORIZON] for row in glyphs]
    n = len(paths[0][fork])
    stop = len(left)
    diffs = tuple(t for t in range(stop) if words[0][fork + t] != words[1][fork + t])
    assert paths[0][fork] == paths[1][fork] and diffs[0] == 0
    assert independent_baseline(left, right, diffs, None)
    assert all(run["allowed"] for run in previous.truth_runs(previous.intervals(left, right), stop, diffs, None))
    deck_maps = [previous.relative(paths[0][fork + t], paths[1][fork + t]) for t in range(stop + 1)]
    assert deck_maps[0] == tuple(range(n))
    peak = 0
    completion = []
    for t, (x, y) in enumerate(zip(left, right, strict=True)):
        before, after = deck_maps[t:t + 2]
        assert (before[x] == y) == (t not in diffs)
        step_change = distance(before, after)
        peak = max(peak, step_change)
        assert t in diffs or step_change == 0
        if limit is not None:
            assert step_change <= limit
        if t not in diffs and t - 1 in diffs:
            completion.append((sum(d < t for d in diffs), before))
    if limit is not None:
        verify_completion(n, left, right, diffs, completion, limit)
        assert independent_baseline(left, right, diffs, limit)
    return left, right, diffs, peak


def precheck():
    rng = random.Random(PRECHECK_SEED)
    counts = Counter()
    for n in (3, 4, 5):
        maps = list(permutations(range(n)))
        distances = [[distance(a, b) for b in maps] for a in maps]
        projections = [[remove_glyph(row, g) for row in maps] for g in range(n)]
        for rows in projections:
            for i, a in enumerate(rows):
                for j, b in enumerate(rows):
                    assert distance(a, b) <= distances[i][j]
                    counts["projection_pairs"] += 1
        for window in range(20):
            limit = (1, 2, 3, 4, 8)[window % 5]
            left = [rng.randrange(n) for _ in range(6)]
            right = [(left[0] + 1) % n, *(rng.randrange(n) for _ in range(5))]
            scores = previous.intervals(left, right)
            expected = len(left)
            for cost in range(1, len(left) + 1):
                for later in combinations(range(1, len(left)), cost - 1):
                    schedule = (0, *later)
                    truth = tiny_schedule(maps, distances, left, right, schedule, limit)
                    allowed = all(row["allowed"] for row in
                                  previous.truth_runs(scores, len(left), schedule, limit / 2))
                    if allowed:
                        force_sat = (counts["tiny_schedules"] + window) % 3 == 0
                        completion, proof = link_schedule(n, left, right, schedule, limit, force_sat)
                        counts["forced_sat_checks"] += force_sat
                        counts["verified_tiny_refutations"] += proof is not None
                        assert truth == (completion is not None)
                    else:
                        assert not truth
                    if truth:
                        expected = min(expected, cost)
                    counts["tiny_schedules"] += 1
            result = minimum(n, left, right, limit)
            assert result["linked"] == expected
            counts["tiny_minima"] += 1

    physical = Counter()
    for n, readers in ((4, (0, 2)), (5, (0, 2)), (6, (0, 3))):
        for width in (2, n):
            by_letter = [[row for row in permutations(range(n)) if row[(r - 1) % n] not in readers
                          and sum(i != v for i, v in enumerate(row)) <= width] for r in readers]
            for _ in range(40):
                check_clock()
                reset = rng.sample(range(n), n)
                key = [rng.choice(choices) for choices in by_letter]
                opening = [rng.randrange(2) for _ in range(2)]
                words = [opening + [a, *(rng.randrange(2) for _ in range(6))] for a in (0, 1)]
                glyphs = previous.encode(words, reset, key, readers)
                paths = previous.physical_replay(words, glyphs, reset, key, readers, width)
                left, right, diffs, _ = physical_truth(words, glyphs, paths, 2, min(n, 2 * width))
                completion, _ = link_schedule(n, left, right, diffs, min(n, 2 * width))
                assert completion is not None
                physical["window_pairs"] += 1
                physical["emissions"] += sum(map(len, words))
                physical["consecutive_unequal"] += any(a + 1 == b for a, b in zip(diffs, diffs[1:]))
                physical["unequal_at_end"] += diffs[-1] == len(left) - 1

    # Reset and the first seven arrows force exactly the cycle on glyphs 0..7.
    # The second run needs fourteen moved endpoints outside that cycle.
    left = [76, *range(7), 77, *range(8, 22, 2)]
    right = [78, *range(1, 8), 79, *range(9, 22, 2)]
    nominated = (0, 8)
    assert len(left) == len(right) == previous.HORIZON
    runs = previous.truth_runs(previous.intervals(left, right), len(left), nominated, 4)
    assert [r["floor"] for r in runs] == [8, 14] and all(r["allowed"] for r in runs)
    completion, proof = link_schedule(previous.N, left, right, nominated, CHANGE_LIMIT)
    assert completion is None and proof is not None
    witness = dict(left=left, right=right, nominated=nominated, baseline_runs=runs,
                   forced_changes=14, link_cap=8, proof=proof,
                   minimum=minimum(previous.N, left, right))

    try:
        replay_rup([[1, 2]], ["0"])
    except ValueError:
        counts["false_proofs_rejected"] += 1
    else:
        raise AssertionError("Independent proof checker accepted a false refutation")
    nonunit = [[1, 2], [-1, 2], [1, -2], [-1, -2]]
    assert certify_exclusion(nonunit)["additions"] > 1
    counts["nonunit_proof_controls"] += 1
    return dict(counts=counts, physical=physical, constructed=witness)


def packet(words, reset, seed, arm):
    width = 4 if arm == "W4" else None
    key, attempts = previous.moves(arm, seed)
    glyphs = previous.encode(words, reset, key, previous.READERS)
    previous.geometry(glyphs, True)
    paths = previous.physical_replay(words, glyphs, reset, key, previous.READERS, width)
    windows = []
    for i, j, fork in previous.REPRESENTATIVES:
        check_clock()
        left, right, diffs, peak = physical_truth([words[i], words[j]], [glyphs[i], glyphs[j]],
                                                   [paths[i], paths[j]], fork,
                                                   None if width is None else 2 * width)
        if width is not None:
            completion, _ = link_schedule(previous.N, left, right, diffs, CHANGE_LIMIT)
            assert completion is not None
        result = minimum(previous.N, left, right)
        if width is not None:
            assert result["linked"] <= len(diffs)
        # Full witness is checked live. A short digest suffices for synthetic replay.
        signature = previous.digest(result.pop("completion"))
        windows.append(dict(**result, completion_sha256=signature, diffs=diffs, max_physical_change=peak))
    return dict(windows=windows, score=sum(w["increase"] for w in windows),
                key_sha256=previous.digest(key), glyphs_sha256=previous.digest(glyphs),
                maximum_row_draws=attempts, emissions=sum(map(len, words)),
                uncapped_truth_survivors=len(windows), linked_truth_survivors=len(windows) if width else None)


def panel(stage):
    base, count, span_offset, required = STAGES[stage]
    languages = {}
    for lang_index, (language, sources) in enumerate(previous.BOOKS.items()):
        books = [previous.read_book(source) for source in sources]
        cases = []
        for index in range(count):
            check_clock()
            seed = base + 1000 * lang_index + index
            span = span_offset + index // 2
            book, prose = books[index % 2]
            words, reset, offsets = previous.material(prose, seed, span)
            w4 = packet(words, reset, seed, "W4")
            free = packet(words, reset, seed, "FREE")
            assert [window["diffs"] for window in w4["windows"]] == [window["diffs"] for window in free["windows"]]
            cases.append(dict(book=book, seed=seed, span=span, root_offsets=offsets,
                              text_sha256=previous.digest(words), reset_sha256=previous.digest(reset),
                              W4=w4, FREE=free, paired_difference=free["score"] - w4["score"]))
        ranges = {arm: [min(case[arm]["score"] for case in cases), max(case[arm]["score"] for case in cases)]
                  for arm in ("W4", "FREE")}
        wins = sum(case["paired_difference"] > 0 for case in cases)
        languages[language] = dict(cases=cases, ranges=ranges, wins=wins, required=required)
    return dict(phase=stage, languages=languages,
                gate=all(entry["wins"] >= entry["required"] for entry in languages.values()))


def public():
    confirmation = read("CONFIRMATION")["data"]
    assert read("PILOT")["data"]["gate"] and confirmation["gate"]
    past = json.loads(subprocess.check_output(["git", "show", SOURCE], cwd=ROOT))["data"]["windows"]
    assert len(past) == len(previous.REPRESENTATIVES)
    windows = []
    for recorded, (i, j, fork), baseline in zip(past, previous.REPRESENTATIVES, (3, 3, 3, 3, 2), strict=True):
        left, right = recorded["left"], recorded["right"]
        assert len(left) == len(right) == previous.HORIZON
        assert all(type(g) is int and 0 <= g < previous.N for g in left + right)
        assert recorded["bodies"] == [previous.NAMES[i], previous.NAMES[j]] and recorded["fork"] == fork
        result = minimum(previous.N, left, right)
        assert result["baseline"] == baseline
        verify_completion(previous.N, left, right, result["schedule"], result["completion"], CHANGE_LIMIT)
        windows.append(dict(bodies=recorded["bodies"], fork=fork, **result))
    agreements = sum(x == y for entry in past for x, y in zip(entry["left"], entry["right"], strict=True))
    assert agreements == 12
    score = sum(window["increase"] for window in windows)
    maxima = {language: {arm: interval[1] for arm, interval in entry["ranges"].items()}
              for language, entry in confirmation["languages"].items()}
    return dict(windows=windows, agreements=agreements, score=score, confirmation_maxima=maxima,
                handoff=score > 0 and all(score > cap for arms in maxima.values() for cap in arms.values()))


def freeze():
    pins = [previous.pin(path) for path in (Path(__file__).resolve(), Path(previous.__file__),
                                           OUT / "PROTOCOL.md", OUT / "START.json")]
    books = {}
    for language, entries in previous.BOOKS.items():
        books[language] = []
        for name, source, size, sha in entries:
            pin = previous.pin(previous.BOOK_DIR / name)
            assert (pin["bytes"], pin["sha256"]) == (size, sha)
            books[language].append(dict(source=source, **pin))
    return dict(pins=pins, books=books, python=sys.version, pysat=pysat.__version__,
                geometry=dict(lengths=previous.LENGTHS, representatives=previous.REPRESENTATIVES,
                              horizon=previous.HORIZON, openings=previous.OPENINGS, readers=previous.READERS),
                precheck_seed=PRECHECK_SEED, stages=STAGES, change_limit=CHANGE_LIMIT,
                conflict_limit=CONFLICT_LIMIT, propagation_limit=PROPAGATION_LIMIT,
                proof_line_limit=PROOF_LINE_LIMIT, public_reference=SOURCE)


def main():
    global DEADLINE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", *SOLVE_STAGES))
    stage = parser.parse_args().stage
    label = stage.upper()
    start = read("START")
    DEADLINE = start["conservative_start_uptime_raw"] + start["hard_awake_seconds"] - CLOSEOUT_RESERVE
    if stage != "freeze":
        frozen = read("FREEZE")["data"]
        assert frozen["pins"][0] == previous.pin(Path(__file__).resolve())
        assert frozen["pins"][1] == previous.pin(Path(previous.__file__))
        assert frozen["pins"][2] == previous.pin(OUT / "PROTOCOL.md")
        assert frozen["pins"][3] == previous.pin(OUT / "START.json")
        assert frozen["python"] == sys.version and frozen["pysat"] == pysat.__version__
        spent = read("INITIAL_PRECHECK")["elapsed_awake_seconds"]
        for earlier in SOLVE_STAGES[:SOLVE_STAGES.index(stage)]:
            entry = read(earlier.upper())
            assert entry["status"] == "complete" and entry["data"].get("gate", True)
            spent += entry["elapsed_awake_seconds"]
        remaining = start["research_solve_replay_awake_seconds"] - spent
        DEADLINE = min(DEADLINE, uptime() + remaining)
    check_clock()
    before = clock()
    write(label + "_START", before)
    wall_start = uptime()
    cpu_start = time.process_time()
    status = "complete"
    try:
        if stage in STAGES:
            data = panel(stage)
        else:
            data = {"freeze": freeze, "precheck": precheck, "public": public}[stage]()
        check_clock()
        payload = {"data": data}
    except Unresolved as exc:
        status, payload = "unresolved", {"reason": str(exc)}
    except Exception as exc:
        status, payload = "failed", {"reason": repr(exc)}
        raise
    finally:
        elapsed = uptime() - wall_start
        cpu = time.process_time() - cpu_start
        write(label, dict(status=status, before=before, after=clock(), elapsed_awake_seconds=round(elapsed, 6),
                          worker_cpu_seconds=round(cpu, 6), **payload))
        print(f"{label} {status} in {elapsed:.3f} awake seconds, {cpu:.3f} CPU seconds", flush=True)
    return int(status != "complete")


if __name__ == "__main__":
    os.environ.setdefault("TMPDIR", str(OUT / "generated"))
    sys.exit(main())
