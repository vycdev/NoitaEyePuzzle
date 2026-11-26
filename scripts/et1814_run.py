"""Run the bounded practice gates and, only after a pushed freeze, feasibility."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
import os
from random import Random
from time import process_time

from et1814_data import (
    BINARY, DRIFT, FORBID, FRAME, HARD, JOINT, K, LANGUAGES, N, NAMES, OUT, ROOT,
    SHORT, SOURCE, WORK, bank, begin, build, controls, digest_packet, elapsed,
    emit, framing, git, match_sites, physical_check, pin, plant, practice,
    prefix_lengths, read, record, rule_plan, seed, tick, toy_oracle, utc, verify, write,
)
from et1814_solver import check, record_positions

PILOT_CPU = 1.20
GATE_TOYS = 320
STAGE_LIMITS = (1500, 2100, 5400, 600)
SOURCE_FILES = (SOURCE, *(ROOT / f"scripts/et1814_{name}.py" for name in ("data", "solver", "run")))
HISTORY = (DRIFT / "FREEZE.json", DRIFT / "STAGE1.json", DRIFT / "STAGE3.json",
           DRIFT / "STAGE4.json", DRIFT / "SOURCES_FINAL.json", JOINT / "FREEZE.json",
           JOINT / "STAGE3.json", FRAME, FORBID / "BASE_PATTERNS.json", FORBID / "EXTRA_PATTERNS.json")


def capped_budget(limit, cap):
    tick(limit)
    return min(cap, max(.001, limit - elapsed()))


def toy_case(i):
    rng = Random(seed("toy", i))
    n, k = 11 + i % 7, 3 + (i // 7) % 3
    rule = ("advance", "hop2", "back3", "insert2", "reverse5",
            "swap_-2_+1_+1_-2", "cycle_-3_+0_+3_+3_-3_+0")[(i // 3) % 7]
    adjacent = i % 11 == 0
    readers = bank("random" if adjacent else "no-adjacent", rng.getrandbits(64), n=n, k=k)
    reset = rng.sample(range(n), n)
    a = rng.choices(readers, k=6)
    b = a[:2] + rng.choices(readers, k=4)
    c = rng.choices(readers, k=5)
    cipher = emit([a, b, c], reset, rule)
    if i % 4 == 1:
        cipher = [[rng.randrange(n) for _ in row] for row in cipher]
    if i % 4 == 2:
        cipher[-1][-1] = rng.randrange(n)
    if i % 9 == 0:
        cipher[1][2] = -1
    return cipher, rule, n, k, adjacent


def toys(limit):
    out = []
    for i in range(GATE_TOYS):
        tick(limit)
        cipher, rule, n, k, adjacent = toy_case(i)
        for tier in ("A", "B") if i % 4 == 0 else ("B",):
            expected = toy_oracle(cipher, rule, tier, n, k, adjacent)
            args = dict(n=n, k=k, adjacent=adjacent, limit=limit, witness=True)
            got = check(cipher, rule, tier, .9, **args)
            key = got.pop("witness", None)
            assert got["verdict"] == ("FEASIBLE" if expected else "INFEASIBLE"), (i, tier, expected, got)
            if key:
                physical_check(cipher, *key, rule, n, k, adjacent)
            if i % 8 == 0:
                raw = check(cipher, rule, tier, .9, **args, filters=False)
                assert raw["verdict"] == got["verdict"], (i, tier, raw["verdict"], got)
            out.append(dict(i=i, n=n, k=k, rule=rule, tier=tier, adjacent=adjacent, **got))
        if (i + 1) % 80 == 0:
            print(f"toy decks {i + 1}/{GATE_TOYS}", flush=True)
    return out


def sparse_rows(locations):
    scopes = sorted({b for b, _, _ in locations})
    bodies = [[-1] * (max(t for b, t, _ in locations if b == scope) + 1) for scope in scopes]
    for b, t, glyph in locations:
        bodies[scopes.index(b)][t] = glyph
    return bodies


def replay_cores(limit):
    joint = read(JOINT / "STAGE3.json")
    drift = read(DRIFT / "STAGE4.json")
    assert joint["raw_eye_reads"] == 1 and drift["raw_eye_reads"] == 3
    assert not joint["witness_export"] and not drift["witness_export"]
    results = {}
    for rule, archive in (("advance", joint), ("hop2", drift)):
        for tier in ("A", "B"):
            name = f"{rule}/{tier}"
            historical = archive["rows"][name]
            assert historical["verdict"] == "INFEASIBLE"
            stored = historical["core"]
            if "positions" in stored:
                coordinates = stored["positions"]
            else:
                coordinates = [[stored[side]["message"], stored[side]["position"]]
                               for side in ("first", "last")]
            locations = [(SHORT.index(body), one_based - 1, 0) for body, one_based in coordinates]
            if rule == "hop2":
                first = min(t for _, t, _ in locations)
                # Arbitrary initial naming absorbs the unobserved prefix of a single body.
                locations = [(b, t - first, g) for b, t, g in locations]
            probe = check(sparse_rows(locations), rule, tier, .5, limit=limit)
            assert probe["verdict"] == "INFEASIBLE", (name, probe)
            for i, _ in enumerate(locations):
                alone = sparse_rows([where for j, where in enumerate(locations) if j != i])
                assert check(alone, rule, tier, .5, limit=limit)["verdict"] == "FEASIBLE"
            results[name] = dict(public_positions=coordinates, synthetic_glyph="one shared label",
                                 unknown_interiors=True, one_position_deletions=2, **probe)

    # Verify that the coordinates alone cannot reproduce the enlarged-bank core:
    # a legal pure-advance trace supplies a satisfiable labelling at those positions.
    widened = drift["rows"]["advance/B"]["core"]["positions"]
    rc = [(SHORT.index(body), position - 1) for body, position in widened]
    r = [2 * j for j in range(K)]
    actual = [(b, t, (r[(b + t) % K] + t) % N) for b, t in rc]
    synthetic = check(sparse_rows(actual), "advance", "B", .5, limit=limit, adjacent=True,
                      witness=True, known=(r, [list(range(N))]))
    assert synthetic.pop("witness", None) and synthetic["verdict"] == "FEASIBLE"
    results["advance/B/widened"] = dict(
        published_positions=widened, historical_partition_published=False,
        status="HISTORICAL_PARTITION_UNAVAILABLE",
        synthetic_position_only_compatible=synthetic["verdict"])
    return results


def decision(cipher, rule, tier, cap, limit, expected=None, supplied=None):
    got = check(cipher, rule, tier, capped_budget(limit, cap), limit=limit,
                witness=True, known=supplied)
    key = got.pop("witness", None)
    if key is not None:
        got["replayed_characters"] = physical_check(cipher, *key, rule, N, K, False)
        if expected is not None:
            got["letters_up_to_site_naming"] = match_sites(expected, key[0], N)
    return got


def stage0():
    retry = (OUT / "STAGE0_START.json").exists()
    limit = begin("STAGE0_RETRY" if retry else "STAGE0", STAGE_LIMITS[0] - tick())
    start = process_time()
    prior = [pin(path) for path in HISTORY]
    build()
    _, _, source_pins = practice()
    tick(limit)
    core_replays = replay_cores(limit)
    toy = toys(limit)
    given, blind = [], []
    rules = ("advance", "hop2", "back3", "reverse5")
    for i, rule in enumerate((rules[0],) * 3 + (rules[1],) * 3 + rules[2:] * 2):
        tick(limit)
        lang = LANGUAGES[i % 2]
        cipher, expected, readers, reset, meta = plant(rule, "correctness", lang, i)
        metadata = dict(rule=rule, lang=lang, i=i, cipher_sha256=digest_packet(cipher), **meta)
        row = decision(cipher, rule, "B", 1.0, limit, expected, (readers, [reset]))
        assert row["verdict"] == "FEASIBLE" and row["replayed_characters"] == 1027
        assert row["letters_up_to_site_naming"] == 1027
        given.append(dict(**metadata, **row))
        row = decision(cipher, rule, "B", PILOT_CPU, limit, expected)
        assert row["verdict"] != "INFEASIBLE"
        blind.append(dict(**metadata, **row))
    record("STAGE0", "PASS", wall_cap_awake_seconds=STAGE_LIMITS[0],
           historical_pins=prior, public_sources=list(source_pins.values()),
           toy_decks=GATE_TOYS, toy_rows=toy, toy_counts=dict(Counter(r["verdict"] for r in toy)),
           supplied_key_rows=given, fully_unknown_companion_rows=blind,
           core_replays=core_replays, raw_eye_reads=0,
           cpu_seconds=round(process_time() - start, 6))


def counts(cells):
    return {cell: dict(Counter(r["verdict"] for r in rows)) for cell, rows in cells.items()}


def power(cells, n_control, min_control):
    tally = counts(cells)
    passed_controls, passed_truth = True, True
    for group, lang in product(("W4", "advance", "true"), LANGUAGES):
        expect = 4 if group == "true" else n_control
        name = f"{group}/{lang}"
        rows = cells.get(name, [])
        if group == "true":
            passed_truth &= (len(rows) == expect and
                             all(r.get("replayed_characters") == 1027 for r in rows))
        else:
            passed_controls &= (len(rows) == expect and
                                tally[name].get("INFEASIBLE", 0) >= min_control)
    return dict(passed_controls=passed_controls, passed_true=passed_truth,
                powered=bool(passed_controls and passed_truth), counts=tally)


def batch(rule, tier, stage, n_control, cap, limit):
    cells = {}
    for group, lang in product(("W4", "advance", "true"), LANGUAGES):
        rows = cells[f"{group}/{lang}"] = []
        for i in range(4 if group == "true" else n_control):
            tick(limit)
            if group == "true":
                cipher, expected, _, _, meta = plant(rule, stage, lang, i + n_control)
            else:
                pair, meta = controls(stage, lang, i)
                cipher, expected = pair[group], None
            got = decision(cipher, rule, tier, cap, limit, expected)
            if group == "true" and got["verdict"] == "INFEASIBLE":
                raise AssertionError(f"False rejection of {stage}/{rule}/{tier}/{lang}/{i}")
            rows.append(dict(i=i, cipher_sha256=digest_packet(cipher), **meta, **got))
    return cells


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    original = read(OUT / "STAGE1_START.json")
    if original is None:
        limit = begin("STAGE1", STAGE_LIMITS[1])
    else:
        assert not (OUT / "PILOT_FREEZE.json").exists()
        limit = begin("STAGE1_RETRY", original["deadline_awake_seconds"] - tick())
    start = process_time()
    ordered, pilot, drift = rule_plan()
    record("PILOT_FREEZE", "FROZEN_BEFORE_DRAW", rules=pilot, stage2_order=ordered,
           drift_rank=drift, selection="All three named rules; four swap and five cycle quantiles by unread drift; ties by increment count and rule name.",
           seed_namespace="EXACTTRACK1814/pilot", comparator="W4 and pure advance",
           groups_per_language=dict(W4=5, advance=5, true=4), min_control_rejections=4,
           supplied_key=False, decisions_cpu_cap=PILOT_CPU, tracker_pins=[pin(f) for f in SOURCE_FILES],
           raw_eye_reads=0)
    result = {}
    for rule in pilot:
        tick(limit)
        cells = batch(rule, "B", "pilot", 5, PILOT_CPU, limit)
        summary = power(cells, 5, 4)
        result[rule] = dict(cells=cells, **summary)
        grades = [summary["counts"][f"{g}/{l}"].get("INFEASIBLE", 0)
                  for g, l in product(("W4", "advance"), LANGUAGES)]
        readbacks = sum(summary["counts"][f"true/{l}"].get("FEASIBLE", 0) for l in LANGUAGES)
        print(f"{rule}/B controls {grades}, true {readbacks}/8", flush=True)
        write(WORK / "pilot_progress.json", result)
    passed = [r for r in pilot if result[r]["passed_controls"]]
    decision_times = [row["cpu_seconds"] for data in result.values()
                      for rows in data["cells"].values() for row in rows]
    panel_cap = min(1.20, max(.08, round(max(decision_times), 2)))
    stage_cpu = round(process_time() - start, 6)
    record("STAGE1", "CONTROLS_PASS" if passed else "STOP_NO_CONTROL_POWER",
           rule_order=pilot, rules=result, control_powered=passed,
           truth_and_control_powered=[r for r in pilot if result[r]["powered"]],
           stage2_budget_cpu_seconds=panel_cap, native_calls=len(decision_times),
           decision_cpu_seconds=round(sum(decision_times), 6), cpu_seconds=stage_cpu, raw_eye_reads=0)
    return bool(passed)


def stage2():
    previous = read(OUT / "STAGE1.json")
    assert previous["status"] == "CONTROLS_PASS"
    limit = begin("STAGE2", STAGE_LIMITS[2])
    start = process_time()
    order = read(OUT / "PILOT_FREEZE.json")["stage2_order"]
    budget = previous["stage2_budget_cpu_seconds"]
    record("PANEL_FREEZE", "FROZEN_BEFORE_DRAW", rules=order, decision_cpu_cap=budget,
           seed_namespace="EXACTTRACK1814/panel", min_control_rejections=8,
           groups_per_language=dict(W4=10, advance=10, true=4),
           tier_A="Test only rules passing Tier B while time allows. Same paired synthetic inputs, separate criterion.",
           required_true_re_encryption=4, raw_eye_reads=0)
    tiers = {"A": {}, "B": {}}
    powered = []
    for tier in ("B", "A"):
        applicable = order if tier == "B" else [r for r, t in powered if t == "B"]
        for rule in applicable:
            if limit - elapsed() < 1.0 + budget * 48:
                break
            tick(limit)
            try:
                cells = batch(rule, tier, "panel", 10, budget, limit)
            except TimeoutError:
                break
            grade = power(cells, 10, 8)
            # Exact per-decision metadata is retained only for complete batches.
            tiers[tier][rule] = dict(cells=cells, **grade)
            if grade["powered"]:
                powered.append([rule, tier])
            print(f"{rule}/{tier} panel powered {grade['powered']}", flush=True)
            write(WORK / f"panel_{tier}_progress.json", tiers[tier])
    # Shard the per-decision receipts to stay within the artifact budget.
    for tier, result in tiers.items():
        entries = list(result.items())
        for offset in range(0, len(entries), 20):
            write(OUT / f"PANEL_{tier}_{offset // 20}.json", dict(entries[offset:offset + 20]))
    a_eligible = [r for r, t in powered if t == "B"]
    record("STAGE2", "COMPLETE" if len(tiers["B"]) == 80 else "TIME_LIMIT",
           powered=powered, tested={t: list(x) for t, x in tiers.items()},
           untested=dict(B=[r for r in order if r not in tiers["B"]],
                         A=[r for r in a_eligible if r not in tiers["A"]]),
           tier_A_ineligible=[r for r in order if r not in a_eligible],
           cpu_seconds=round(process_time() - start, 6), raw_eye_reads=0)


def stage3():
    limit = begin("STAGE3", STAGE_LIMITS[3])
    start = process_time()
    panel = read(OUT / "STAGE2.json")
    previous = read(OUT / "PANEL_FREEZE.json")
    legacy = read(DRIFT / "FREEZE.json")
    stage0_receipt = read(OUT / "STAGE0.json")
    for historical in stage0_receipt["historical_pins"]:
        verify(historical)
    eyes = legacy["eye"]
    record("FREEZE", "FROZEN_BEFORE_EYE", powered=panel["powered"],
           decision_cpu_cap=previous["decision_cpu_cap"], core_cpu_cap=8.0,
           core_attempt_cap=.25, raw_eye_reads=0, witness_export=False, key_export=False,
           lengths=framing()["lengths"], opening_pairs=framing()["opening_pairs"],
           one_read_per_rule_and_tier=True, input=eyes["input"], expected_sha256=eyes["expected_sha256"],
           framing="Discard the initial framing glyph in every message.",
           inputs_used="Prior position-only cores, opening tree, lengths and synthetic controls.",
           fresh_prediction="Exact compact-rule feasibility for each powered Tier A or B pair.",
           pins=[pin(p) for p in (*SOURCE_FILES, OUT / "PANEL_FREEZE.json", OUT / "STAGE2.json",
                                 *sorted(OUT.glob("PANEL_[AB]_*.json")))],
           cpu_seconds=round(process_time() - start, 6), stage_deadline_awake=limit)


def verify_pushed(frozen):
    origin = git("ls-remote", "origin", "refs/heads/main").decode().split()[0]
    git("fetch", "--no-tags", "origin", "main")
    files = [OUT / "FREEZE.json", *(ROOT / entry["path"] for entry in frozen["pins"])]
    for file in files:
        if git("show", f"{origin}:{file.relative_to(ROOT)}") != file.read_bytes():
            raise ValueError(f"Frozen file differs on origin: {file.relative_to(ROOT)}")
    for entry in frozen["pins"]:
        verify(entry)
    return origin


def verify_powered(frozen):
    panel = read(OUT / "STAGE2.json")
    assert panel["raw_eye_reads"] == 0 and frozen["powered"] == panel["powered"]
    pairs = [tuple(pair) for pair in frozen["powered"]]
    assert len(pairs) == len(set(pairs))
    for tier in ("A", "B"):
        cells_by_rule = {}
        for shard in sorted(OUT.glob(f"PANEL_{tier}_*.json")):
            cells_by_rule.update(read(shard))
        actual = {rule for rule, stats in cells_by_rule.items()
                  if power(stats["cells"], 10, 8)["powered"]}
        assert actual == {rule for rule, t in pairs if t == tier}


def reduce_core(cipher, result, rule, tier, frozen, limit):
    cpu_start = process_time()
    if "positions" in result:
        positions = result["positions"]
        if result["proof"] == "exact short-window search":
            # Include prefix positions needed to certify equal decks at the
            # starting clock of a two-branch window.
            scopes = {b for b, _ in positions}
            if len(scopes) == 2:
                start = min(t for _, t in positions)
                a, b = sorted(scopes)
                assert cipher[a][:start] == cipher[b][:start]
                positions = [[m, t] for m in (a, b) for t in range(start)] + positions
        return dict(method=result["proof"], positions=record_positions(positions), search_replays=0)

    remaining = lambda: frozen["core_cpu_cap"] - (process_time() - cpu_start)
    sizes = list(map(len, cipher))
    trials = 0
    for cutoff in (16, 24, 32, 48, 64, 96):
        if cutoff >= max(sizes) or remaining() <= 0 or elapsed() >= limit:
            break
        trial = [min(cutoff, current) for current in sizes]
        status = check([row[:n] for row, n in zip(cipher, trial)], rule, tier,
                       min(remaining(), frozen["core_attempt_cap"]), limit=limit)
        trials += 1
        if status["verdict"] == "INFEASIBLE":
            sizes = trial
            break
    for i, size in enumerate(sizes):
        for new in (0, size // 4, size // 2, size * 3 // 4):
            if new >= sizes[i] or remaining() <= 0 or elapsed() >= limit:
                continue
            trial = sizes.copy()
            trial[i] = new
            rows = [row[:n] for row, n in zip(cipher, trial) if n]
            if not rows:
                continue
            status = check(rows, rule, tier, min(remaining(), frozen["core_attempt_cap"]), limit=limit)
            trials += 1
            if status["verdict"] == "INFEASIBLE":
                sizes = trial
                break
    positions = [(b, t) for b, size in enumerate(sizes) for t in range(size)]
    return dict(method="exact certified prefix set", positions=record_positions(positions),
                search_replays=trials, cpu_seconds=round(process_time() - cpu_start, 6))


def stage4():
    frozen = read(OUT / "FREEZE.json")
    limit = begin("STAGE4", HARD - tick() - 180)
    origin = verify_pushed(frozen)
    assert frozen["status"] == "FROZEN_BEFORE_EYE"
    assert not frozen["key_export"] and not frozen["witness_export"]
    verify_powered(frozen)
    prior_outcomes = OUT / "STAGE4.json"
    if prior_outcomes.exists() or any(WORK.glob("eye_*.lock")):
        raise FileExistsError("A prior exacttrack Eye attempt has a guard, so this stage cannot repeat")
    count, results = 0, {}
    cpu_start = process_time()
    for rule, tier in frozen["powered"]:
        if elapsed() >= limit:
            break
        tick(limit)
        with (WORK / f"eye_{rule}_{tier}.lock").open("x") as guard:
            guard.write(utc() + "\n")
            guard.flush()
            os.fsync(guard.fileno())
        raw = (ROOT / frozen["input"]).read_bytes()
        count += 1
        assert sha256(raw).hexdigest() == frozen["expected_sha256"]
        messages = json.loads(raw)["messages"]
        cipher = [messages[name]["values"][1:] for name in NAMES]
        del raw, messages
        assert list(map(len, cipher)) == frozen["lengths"]
        assert prefix_lengths(cipher) == list(map(tuple, frozen["opening_pairs"]))
        got = check(cipher, rule, tier, frozen["decision_cpu_cap"], limit=limit, witness=False)
        if got["verdict"] == "INFEASIBLE":
            got["core"] = reduce_core(cipher, got, rule, tier, frozen, limit)
        got.pop("positions", None)
        results[f"{rule}/{tier}"] = got
        del cipher
        write(WORK / "eye_progress.json", results)
        print(f"{rule}/{tier} {got['verdict']}", flush=True)
        if got["verdict"] == "FEASIBLE":
            break
    record("STAGE4", "FEASIBLE_STOP" if any(r["verdict"] == "FEASIBLE" for r in results.values())
           else "COMPLETE" if count == len(frozen["powered"]) else "TIME_LIMIT",
           raw_eye_reads=count, witness_export=False, key_export=False, readable_text=False,
           frozen_origin=origin, cpu_seconds=round(process_time() - cpu_start, 6), rows=results,
           unrun=[f"{r}/{t}" for r, t in frozen["powered"] if f"{r}/{t}" not in results])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("0", "1", "2", "3", "4"))
    args = parser.parse_args()
    if args.stage in ("1", "2", "4") and not BINARY.exists():
        build()
    (stage0, stage1, stage2, stage3, stage4)[int(args.stage)]()


if __name__ == "__main__":
    main()
