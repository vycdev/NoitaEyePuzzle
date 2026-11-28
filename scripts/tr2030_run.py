"""Checkpointed step 2030 practice repairs and authorized Eye structure tests."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
from itertools import combinations, pairwise, product
import json
import os
from pathlib import Path
from random import Random
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/spacetrim_2030_20261128"
WORK = OUT / "generated"
for name in ("TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME"):
    os.environ[name] = str(WORK)
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

from sc2029_model import component_audit, enumerate_spaces, literal_component_check, minimal_core
from sc2029_run import (EYE_NAMES, PRICE, PREVIOUS, TAGS, eye_bodies, practice_input, settings)
from tr2030_model import MODES, crossing, glyph_pair, minimum_cut, repairs, supports, window_pairs, witness

# The earlier runner initializes its own environment on import.
for name in ("TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME"):
    os.environ[name] = str(WORK)

PRIOR = ROOT / "results/spaceclass_2029_20261128"
HOMOPHONIC = ("price-en1", "price-en2", "price-fi1", "price-fi2")
ENDPOINT_COUNTS = {
    "price-en1": (1,), "price-en2": (2, 1),
    "price-fi1": (3,), "price-fi2": (1, 2, 3),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def pin(path):
    raw = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(raw), sha256=sha256(raw).hexdigest())


def verified(spec):
    path = ROOT / spec["path"]
    assert pin(path) == spec
    return read(path)


def write(path, data, *, compact=False):
    assert not path.exists(), path
    temp = WORK / f".{path.name}.tmp"
    temp.write_text(json.dumps(data, indent=None if compact else 2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def awake():
    start = read(OUT / "START.json")
    return (clock_gettime(CLOCK_UPTIME_RAW) - start["resume_sample_uptime"]
            + start["pre_resume_awake_seconds"])


def remaining(reserve=100):
    seconds = read(OUT / "START.json")["hard_awake_seconds"] - awake() - reserve
    if seconds <= 0:
        raise TimeoutError("Reached the measured awake limit less the closeout reserve.")
    return seconds


def receipt(name, **data):
    remaining(0)
    data.update(utc=datetime.now(timezone.utc).isoformat(), awake_seconds=round(awake(), 3))
    write(OUT / f"{name}.json", data)
    print(name, data.get("status", ""), f"{data['awake_seconds']:.3f}s", flush=True)


def begin(stage):
    remaining()
    path = OUT / f"STAGE{stage}_START.json"
    if not path.exists():
        receipt(f"STAGE{stage}_START", status="STARTED")
    return process_time()


def rng(label):
    seed = int.from_bytes(sha256(f"tr2030-v1/{label}".encode()).digest()[:8], "big")
    return Random(seed)


def geometry():
    original, pairs = settings()
    windows = window_pairs(read(PRICE / "TIES.json")["trim_windows"])
    assert list(supports(windows)) == pairs and len(windows) == 18
    return original, windows, pairs


def literals_ok(bodies, selected, limit):
    """Independent body rules for brute-force toys, using actual space locations."""
    positions = [[j for j, g in enumerate(row) if g in selected] for row in bodies]
    total = sum(map(len, positions))
    volume = sum(map(len, bodies))
    return (volume <= 10 * total and 4 * total <= volume
            and all(2 <= b - a <= limit + 1 for row in positions for a, b in pairwise(row)))


def brute(bodies, windows, mode, limit):
    """Enumerate candidate classes and all legal repair actions on the toys."""
    glyphs = sorted({g for row in bodies for g in row})
    choices = [set(g for g, take in zip(glyphs, flags, strict=True) if take)
               for flags in product((False, True), repeat=len(glyphs))]
    choices = [selected for selected in choices if literals_ok(bodies, selected, limit)]
    if not choices:
        return None, []
    pairs = set(p for window in windows for p in window)
    best = float("inf")
    admitted = set()
    if mode == "A":
        actions = ((n, pairs - set(dropped))
                   for n in range(len(pairs) + 1) for dropped in combinations(sorted(pairs), n))
    else:
        options = []
        for window in windows:
            width = len(window)
            actions_for_window = [(0, window), (width if mode == "B" else 1, [])]
            if mode == "B":
                actions_for_window.extend((left + right, window[left:width - right])
                                          for left in range(7) for right in range(7)
                                          if 0 < left + right <= width)
            options.append(actions_for_window)
        actions = ((sum(cost for cost, _ in plan), {p for _, kept in plan for p in kept})
                   for plan in product(*options))
    for cost, kept in actions:
        if cost > best:
            if mode == "A":
                break
            continue
        for selected in choices:
            if all((bodies[i][s] in selected) == (bodies[j][t] in selected)
                   for (i, s), (j, t) in kept):
                if cost < best:
                    best = cost
                    admitted.clear()
                admitted.add(tuple(sorted(selected)))
    return best, [list(row) for row in sorted(admitted)]


def toy_cases():
    rows = []
    for case in range(6):
        rand = rng(f"toy/{case}")
        limit = 20 if case != 4 else 5
        if case == 5:
            bodies = [[0] * 24, [0] * 18]
            windows = [[((0, 5), (1, 4))]]
        else:
            bodies = [[rand.randrange(1, 6) if (j - k) % (5 if case == 4 else 8) else 0
                       for j in range(40)] for k in (1, 2)]
            same = [((0, j), (1, j + 1)) for j in range(1, 23)]
            wrong = [((0, j), (1, j)) for j in (1, 9, 17)]
            if case == 0:
                windows = [same[:5], same[5:8]]
            elif case == 1:
                windows = [[wrong[0], *same[:4]], [*same[3:5], wrong[0]]]
            elif case == 2:
                windows = [[*same[:7], wrong[1], *same[7:14]]]
            elif case == 3:
                windows = [[*same[:5], wrong[1]], [wrong[2], *same[5:9]], same[2:6]]
            else:
                windows = [[wrong[0], *same[:5]], [*same[5:9], wrong[1]]]
        tested = {}
        for mode in MODES:
            best, expected = brute(bodies, windows, mode, limit)
            result = repairs(bodies, windows, mode, remaining, cap=65, limit=limit)
            assert result["exhaustive"] and (result["minimum"], result["classes"]) == (best, expected)
            for selected in expected:
                witness(bodies, windows, mode, selected, best, limit)
            tested[mode] = result
        rows.append(dict(case=case, positions=sum(map(len, bodies)), window_widths=list(map(len, windows)),
                         distinct_pairs=len(supports(windows)), word_limit=limit, results=tested))
    return rows


def stage0():
    started = begin(0)
    original, windows, pairs = geometry()
    previous = read(PRIOR / "STAGE2.json")
    if not (OUT / "EYE_ACCESS.json").exists():
        receipt("EYE_ACCESS", status="AUTHORIZED_STRUCTURAL_READ",
                source={k: read(PRIOR / "EYE_ACCESS.json")[k] for k in ("path", "bytes", "sha256")},
                permission="Owner/orchestrator step 2030, lane 3, RESEARCH_STATE queue item 0",
                prior_knowledge="Step 2029 used all nine bodies; repaired ties, exclusion and 78+5 split known.",
                unexamined="Exact repair costs, leave-one-window-out and 10-by-10 cut.")
    body_path = WORK / "EYE_BODIES.json"
    if body_path.exists():
        bodies = read(body_path)
    else:
        bodies = eye_bodies(original, read(PRIOR / "EYE_ACCESS.json"))
        write(body_path, bodies, compact=True)
    audit = component_audit(bodies, pairs)
    assert audit == previous["components"] and [len(row["glyphs"]) for row in audit] == [78, 1, 1, 1, 1, 1]
    replay = {}
    for label, limit, density in (("primary", 20, True), ("robustness", 30, False)):
        decision, exact, found = enumerate_spaces(bodies, pairs, limit, density, remaining())
        assert exact and found == literal_component_check(bodies, pairs, limit, density)
        assert (decision, found) == (previous[label]["verdict"], previous[label]["solutions"])
        replay[label] = dict(verdict=decision, classes=found)
    core = minimal_core(bodies, pairs, 20, True, remaining)
    assert core["size"] == previous["primary"]["minimal_core"]["size"] == 72
    receipt("STAGE0", status="PASS", stage_cpu_s=process_time() - started,
            model="tr2030-v1", replay=replay, replay_core_size=core["size"],
            components=audit, eye_cache=pin(body_path), toy_sheets=toy_cases(),
            windows=len(windows), distinct_pairs=len(pairs), window_occurrences=sum(map(len, windows)))


def corrupt_endpoints(bodies, selected, original, trimmed, counts, tag):
    windows = window_pairs(trimmed)
    covered = set(supports(windows))
    rng_state = rng(f"endpoints/{tag}")
    groups = []
    for count in sorted(counts, reverse=True):
        candidates = []
        for w, (actual, repaired) in enumerate(zip(original, trimmed, strict=True)):
            i, start, j, other, width = actual
            lead = repaired[1] - start
            trail = width - lead - repaired[4]
            assert repaired[3] - other == lead and min(lead, trail) >= 0
            ranges = [("left", range(-count, 0), range(lead)),
                      ("right", range(width, width + count), range(width - trail, width))]
            for end, outer, bridge in ranges:
                if any(not (0 <= start + d < len(bodies[i]) and 0 <= other + d < len(bodies[j]))
                       for d in outer):
                    continue
                extra = [((i, start + d), (j, other + d)) for d in outer]
                clean = [((i, start + d), (j, other + d)) for d in bridge]
                assert all(not crossing(selected, glyph_pair(bodies, p)) for p in clean)
                if all(p not in covered for p in extra) and any(
                        crossing(selected, glyph_pair(bodies, p)) for p in extra):
                    candidates.append((w, end, extra, clean))
        rng_state.shuffle(candidates)
        groups.append(candidates)
    plan = next((choice for choice in product(*groups)
                 if len({w for w, _, _, _ in choice}) == len(counts)
                 and len({p for _, _, extra, _ in choice for p in extra}) == sum(counts)), None)
    if plan is None:
        raise ValueError(f"No disjoint genuinely wrong endpoint extension plan for {tag}.")
    chosen = []
    for w, end, extra, clean in plan:
        windows[w] = extra + clean + windows[w] if end == "left" else windows[w] + clean + extra
        chosen.append(dict(window=w + 1, end=end, pairs=extra, restored_true_pairs=clean))
    return windows, chosen


def insert_wrong_pairs(bodies, selected, windows, tag):
    chosen = []
    result = [window[:] for window in windows]
    covered = set(supports(windows))
    rng_state = rng(f"insertions/{tag}")
    eligible = [w for w, window in enumerate(windows) if len(window) >= 14]
    for w in rng_state.sample(eligible, 3):
        (i, _), (j, _) = windows[w][0]
        candidates = [((i, a), (j, b)) for a in range(len(bodies[i])) for b in range(len(bodies[j]))
                      if ((i, a), (j, b)) not in covered
                      and ((bodies[i][a] in selected) != (bodies[j][b] in selected))]
        pair = rng_state.choice(candidates)
        offset = rng_state.randrange(7, len(windows[w]) - 6)
        result[w].insert(offset, pair)
        chosen.append(dict(window=w + 1, inserted_before_offset=offset, pairs=[pair]))
        covered.add(pair)
    return result, chosen


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    started = begin(1)
    original, clean_windows, pairs = geometry()
    trim = read(PRICE / "TIES.json")["trim_windows"]
    prior = read(PRIOR / "STAGE1.json")
    specs = {Path(spec["path"]).name: spec for spec in prior["retained"]}
    cohorts = verified(specs["PRACTICE_INPUTS.json"])
    answers = verified(specs["PRACTICE_ANSWERS.json"])
    pilot_windows = {}
    declarations = {}
    for tag in TAGS:
        bodies = cohorts[tag]["positive"]
        labels = set(answers[tag])
        assert literals_ok(bodies, labels, 20)
        assert all(not crossing(labels, glyph_pair(bodies, p)) for p in pairs)
        if tag in ENDPOINT_COUNTS:
            changed, additions = corrupt_endpoints(bodies, labels, original["windows"], trim,
                                                   ENDPOINT_COUNTS[tag], tag)
            arm = "endpoints"
        else:
            changed, additions = insert_wrong_pairs(bodies, labels, clean_windows, tag)
            arm = "wrong_pairs"
        new_pairs = set(supports(changed)) - set(pairs)
        errors = {pair for row in additions for pair in row["pairs"]}
        restored = {pair for row in additions for pair in row.get("restored_true_pairs", [])}
        assert new_pairs == (errors | restored) - set(pairs)
        assert all(not crossing(labels, glyph_pair(bodies, p)) for p in restored)
        mismatches = sum(crossing(labels, glyph_pair(bodies, p)) for p in errors)
        assert mismatches >= len(additions)
        pilot_windows[tag] = changed
        declarations[tag] = dict(arm=arm, planted_errors=len(errors), role_mismatches=mismatches,
                                 injection=additions)
    freezes = dict(model="tr2030-v1", ortools=version("ortools"), workers=1, word_limit=20,
                   density=[0.10, 0.25], max_end_trim=6, practice_pins=specs, pilot_design=declarations,
                   input_pins=[pin(PRICE / "TIES.json"), pin(PRIOR / "STAGE2.json"),
                               pin(PREVIOUS / "STAGE0.json")],
                   script_pins=[pin(ROOT / "scripts" / name) for name in
                                ("tr2030_run.py", "tr2030_model.py", "sc2029_model.py", "sc2029_run.py")],
                   costs=dict(A="Distinct repaired aligned coordinate pairs, with occurrence deduplication",
                              B="Window endpoint offsets, each comprising one cell at each aligned end. "
                                "No double charge within a window; full drop costs its width.",
                              C="Window count, with a shared tie surviving any retained support"),
                   gate="A is the common pair-error measure: at least 6/8 positives recover their planted "
                        "class at minimum <= planted pair errors with at most 64 classes, and at least "
                        "6/8 negative A minima exceed the largest positive A. B and C recovery are separate.",
                   export_rule="Gate passes, and Eye A or B is inside that objective's full positive range "
                               "and strictly below every negative minimum for that objective.",
                   homophonic=dict(tags=HOMOPHONIC, generator="independent draws from fixed disjoint "
                                  "per-token glyph pools on the same practice source and copy geometry",
                                  tokens=27, pool_sizes=[4, 4] + [3] * 25))
    freeze_path = OUT / "FREEZE.json"
    if not freeze_path.exists():
        receipt("FREEZE", **freezes)
    else:
        assert json.loads(json.dumps(freezes)) == {k: v for k, v in read(freeze_path).items()
                                                    if k not in ("utc", "awake_seconds")}
    rows = {}
    for tag in TAGS:
        row = dict(declarations[tag])
        for arm, windows in (("positive", pilot_windows[tag]), ("separator", clean_windows)):
            outcomes = {}
            for mode in MODES:
                path = WORK / f"pilot-{tag}-{arm}-{mode}.json"
                if not path.exists():
                    measured = process_time()
                    bodies = cohorts[tag][arm]
                    result = repairs(bodies, windows, mode, remaining)
                    assert result["minimum"] is not None
                    for selected in result["classes"]:
                        witness(bodies, windows, mode, selected, result["minimum"])
                    result["cpu_s"] = process_time() - measured
                    write(path, result, compact=True)
                result = read(path)
                summary = dict(minimum=result["minimum"], exhaustive=result["exhaustive"],
                               classes_observed=len(result["classes"]), cpu_s=result["cpu_s"])
                if arm == "positive":
                    summary["planted_observed"] = answers[tag] in result["classes"]
                    summary["planted_class"] = answers[tag]
                    summary["recovered"] = (summary["planted_observed"] and result["exhaustive"]
                                            and len(result["classes"]) <= 64
                                            and result["minimum"] <= row["planted_errors"])
                    if summary["planted_observed"]:
                        summary["planted_witness"] = witness(cohorts[tag][arm], windows, mode, answers[tag],
                                                             result["minimum"])
                outcomes[mode] = summary
                print(tag, arm, mode, summary["minimum"], summary["classes_observed"], flush=True)
            row[arm] = outcomes
        rows[tag] = row
    positive = {mode: [r["positive"][mode]["minimum"] for r in rows.values()] for mode in MODES}
    negative = {mode: [r["separator"][mode]["minimum"] for r in rows.values()] for mode in MODES}
    recoveries = {mode: sum(r["positive"][mode]["recovered"] for r in rows.values()) for mode in MODES}
    separated = sum(n > max(positive["A"]) for n in negative["A"])
    receipt("STAGE1", status="PASS" if recoveries["A"] >= 6 and separated >= 6 else "FAIL",
            stage_cpu_s=process_time() - started, rows=rows, positive_minima=positive, negative_minima=negative,
            positive_recovered=recoveries, negative_above_largest_positive_A=separated, sheet_order=TAGS,
            solver_cpu_s=sum(r[arm][m]["cpu_s"] for r in rows.values()
                             for arm in ("positive", "separator") for m in MODES))


def homophonic(tag, pairs):
    ticket = read(PREVIOUS / "STAGE0.json")["inputs"]["sheets"][tag]
    packed, spec = practice_input(tag, ticket)
    plain = packed["answer"]["plaintext"]
    rand = rng(f"homophonic/{tag}")
    glyphs = rand.sample(range(83), 83)
    sizes = [4, 4] + [3] * 25
    pools = {}
    for token, size in enumerate(sizes):
        pools[token], glyphs = glyphs[:size], glyphs[size:]
    assert not glyphs
    inverse = {g: token for token, glyph_set in pools.items() for g in glyph_set}
    sheets = []
    for row in plain:
        encoded = []
        for token in row:
            encoded.append(rand.choice([g for g in pools[token] if g not in encoded[-1:]]))
        sheets.append(encoded)
    assert [[inverse[g] for g in row] for row in sheets] == plain
    assert all(plain[i][s] == plain[j][t] for (i, s), (j, t) in pairs)
    return sheets, spec, inverse


def cut_stage(bodies, pairs, cohorts):
    outputs = {}
    for tag, rows in [("Eyes", bodies)] + [(tag, cohorts[tag]["separator"]) for tag in TAGS]:
        outputs[tag] = minimum_cut(rows, pairs, remaining)
        print("cut", tag, outputs[tag]["minimum"], flush=True)
    controls = {}
    for tag in HOMOPHONIC:
        rows, source, inverse = homophonic(tag, pairs)
        result = minimum_cut(rows, pairs, remaining)
        assert all(len({inverse[g] for g in group["glyphs"]}) == 1
                   for group in component_audit(rows, pairs))
        controls[tag] = result | dict(source=source, observed_glyphs=len({g for row in rows for g in row}),
                                     observed_tokens=len({inverse[g] for row in rows for g in row}))
    return dict(eye=outputs.pop("Eyes"), separator=outputs, homophonic=controls)


def stage2():
    pilot = read(OUT / "STAGE1.json")
    started = begin(2)
    _, windows, pairs = geometry()
    stage0 = read(OUT / "STAGE0.json")
    bodies = verified(stage0["eye_cache"])
    frozen = read(OUT / "FREEZE.json")
    assert all(pin(ROOT / spec["path"]) == spec for spec in frozen["script_pins"] + frozen["input_pins"])
    cohorts = verified(frozen["practice_pins"]["PRACTICE_INPUTS.json"])
    outcomes = {}
    for mode in MODES:
        path = WORK / f"eye-{mode}.json"
        if not path.exists():
            measured = process_time()
            result = repairs(bodies, windows, mode, remaining, cap=4097)
            assert result["minimum"] is not None
            result["cpu_s"] = process_time() - measured
            write(path, result, compact=True)
        result = read(path)
        classes = result.pop("classes")
        result["classes"] = [witness(bodies, windows, mode, selected, result["minimum"])
                             for selected in classes]
        result["class_count"] = len(classes)
        outcomes[mode] = result
        print("Eyes", mode, result["minimum"], len(classes), result["exhaustive"], flush=True)
    leave_one = []
    for w, window in enumerate(windows):
        remaining()
        kept = list(supports(windows[:w] + windows[w + 1:]))
        groups = component_audit(bodies, kept)
        decision, _, classes = enumerate_spaces(bodies, kept, 20, True, remaining(), cap=1)
        assert decision != "UNKNOWN"
        check = literal_component_check(bodies, kept, 20, True)
        assert check is not None and bool(check) == bool(classes)
        leave_one.append(dict(window=w + 1, removed_distinct_pairs=len(pairs) - len(kept),
                              support_count=len(window), component_sizes=[len(g["glyphs"]) for g in groups],
                              component_cells=[g["cells"] for g in groups],
                              feasible=bool(classes), classes=check))
    cut_path = WORK / "cuts.json"
    if not cut_path.exists():
        measured = process_time()
        cut = cut_stage(bodies, pairs, cohorts)
        cut["cpu_s"] = process_time() - measured
        write(cut_path, cut)
    cut = read(cut_path)
    against = {}
    for mode, result in outcomes.items():
        pos = pilot["positive_minima"][mode]
        neg = pilot["negative_minima"][mode]
        value = result["minimum"]
        against[mode] = dict(positive_range=[min(pos), max(pos)], negative_range=[min(neg), max(neg)],
                             within_positive=min(pos) <= value <= max(pos), below_every_negative=value < min(neg))
    eligible = [m for m in ("A", "B") if against[m]["within_positive"] and against[m]["below_every_negative"]]
    receipt("STAGE2", status="EXACT", stage_cpu_s=process_time() - started, framing=list(EYE_NAMES),
            outcomes=outcomes, leave_one_window_out=leave_one, cuts=cut, pilot_comparison=against,
            export_objectives=eligible if pilot["status"] == "PASS" else [],
            pilot_qualified=pilot["status"] == "PASS",
            solver_cpu_s=sum(r["cpu_s"] for r in outcomes.values()) + cut["cpu_s"],
            readable_text=False, recovery_gate_credit=False)


def stage3():
    started = begin(3)
    result = read(OUT / "STAGE2.json")
    modes = result["export_objectives"]
    if not modes:
        reason = ("Pilot gate failed; a numerically close Eye result would be uninformative."
                  if not result["pilot_qualified"]
                  else "Neither Eye A nor Eye B is in the positive range and below all negatives.")
        receipt("STAGE3", status="GATED", reason=reason, stage_cpu_s=process_time() - started)
        return
    bodies = verified(read(OUT / "STAGE0.json")["eye_cache"])
    _, _, published_pairs = geometry()
    ties = read(PRICE / "TIES.json")
    opened = {tuple(tuple(cell) for cell in pair) for pair in ties["prefix_edges"]}
    ends = read(PRICE / "STAGE1.json")["eye"]["ends"]
    indexed = {}
    for mode in modes:
        for row in result["outcomes"][mode]["classes"]:
            labels = set(row["glyphs"])
            assert all(not crossing(labels, glyph_pair(bodies, pair)) for pair in opened)
            suspect = {tuple(tuple(cell) for cell in p) for p in row["removed_pairs"]}
            assert suspect <= set(published_pairs)
            assert all(not crossing(labels, glyph_pair(bodies, p)) for p in set(published_pairs) - suspect)
            schedule = tuple(tuple(j for j in range(end) if bodies[b][j] in labels)
                             for b, end in enumerate(ends))
            if len(indexed) < 64 or schedule in indexed:
                indexed.setdefault(schedule, []).append(dict(objective=mode, **row))
    receipt("EYE_SCHEDULES", status="EXPORTED", pre_window_ends=ends, ties=pin(PRICE / "TIES.json"),
            schedules=[dict(pre_window_space_positions=k, variants=v) for k, v in indexed.items()],
            read_or_scored_letters=False)
    receipt("STAGE3", status="DONE", schedules=len(indexed), stage_cpu_s=process_time() - started)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("0", "1", "2", "3", "all"))
    pick = parser.parse_args().stage
    for n, stage in enumerate((stage0, stage1, stage2, stage3)):
        if pick in (str(n), "all") and not (OUT / f"STAGE{n}.json").exists():
            stage()
