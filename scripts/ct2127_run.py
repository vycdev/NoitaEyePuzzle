"""Exercise the checked crib proof ladder on the synthetic dev and fresh panels."""

import asyncio
from collections import Counter
from hashlib import sha256
from random import Random
from statistics import fmean, median
from time import process_time
import sys

from cp2106_engine import exhaustive, inverse_encrypt, toy_keys, verify_key
from ct2127_common import (DEV, OUT, ROOT, SIZES, WORK, archived_crib, awake, check, checkpoint,
                           opened_dev, packet, pin, pinned, read, setup, stage, write)
from ct2127_pools import BOOKS, decoded
from ct2127_proof import FIXED, HORIZONS, MARGIN, Timeline, clipped, exact_size, prove, valid_full_key
from ct2127_range import REFUTED
from jl1966_cases import rotate

VERSION = "tt2127-v1"
SAMPLE_SEED = "ct2127/tt2127-v1/wrong-opening-sample"
CAP = 300
TRUTH_CAP = 300
PILOT_SAMPLE = 10
MAIN_SAMPLE = 8
PILOT_BAR = .70
MAIN_BAR = .80
FULL = "full"
LADDER = [("joint", horizon, seconds) for horizon, seconds in HORIZONS]
LADDER.append(("fixed", None, FIXED))


def max_length(case):
    return max(map(len, case["ciphertext"]))



async def solve(case, directory, cap, deadline, progress):
    assert set(case) == {"n", "reader_count", "ciphertext", "pattern"}
    timeline = Timeline(cap - MARGIN, deadline)
    eliminated = set()
    row = dict(status="OPEN", attempts=[], cap_cpu_s=cap, witness=None)
    maximum = max_length(case)
    for rung, horizon, seconds in LADDER:
        label = FULL if horizon is None else str(horizon)
        widths = [(size, size) for size in SIZES if size not in eliminated] if rung == "fixed" else [
            (min(SIZES), max(SIZES))]
        for width in widths:
            if timeline.limit - timeline.spent < 2 or awake() >= deadline:
                break
            name = f"{rung}-{label}-{width[0]}-{width[1]}"
            charge = timeline.slice(seconds)
            result = await prove(case, width, horizon or maximum, directory / name, charge)
            decision_started = process_time()
            timeline.spent += charge.spent
            row["attempts"].append(dict(result, rung=f"{rung}-{label}"))
            if result["status"] == "KEYLESS":
                assert result["certificate"]["checker_verdict"] == "s VERIFIED"
                eliminated.update(result["sizes"])
            if result["status"] in ("PREFIX_KEY", "FULL_KEY"):
                witness = read(pinned(result["witness"]))
                accepted = valid_full_key(case, witness)
                if accepted is not None:
                    path = directory / "full_key.json"
                    write(path, accepted)
                    row.update(status="KEY", witness=pin(path), witness_size=exact_size(accepted))
            timeline.spent += process_time() - decision_started
            row.update(eliminated=sorted(eliminated), cpu_s=round(timeline.spent, 6))
            if timeline.spent > cap:
                row.update(status="CPU_OVERRUN", witness=None)
            elif len(eliminated) == len(SIZES):
                row["status"] = "REFUTED"
            progress(row)
            if row["status"] != "OPEN":
                return row
        if timeline.limit - timeline.spent < 2 or awake() >= deadline:
            break
    if awake() >= deadline:
        row["status"] = "AWAKE_LIMIT"
    row.update(eliminated=sorted(eliminated), cpu_s=round(timeline.spent, 6))
    return row


def toy_panel():
    rng = Random("ct2127/brute/toys/v1")
    widths = (2, 3, 4)
    group = {size: list(toy_keys(5, 2, size)) for size in widths}
    assert all(group.values())
    rows = []
    late_count = 0
    for trial in range(200):
        size = widths[trial % len(widths)]
        reset, pull, sites = rng.choice(group[size])
        body = [rng.choices(range(2), k=10) for _ in range(2)]
        glyphs = inverse_encrypt(body, reset, pull, sites)
        pattern = [line[:4] for line in body]
        mode = ("legal", "clash", "suffix")[len(rows) % 3]
        if mode == "clash":
            pattern = [pattern[0], [1 - pattern[0][0], *pattern[0][1:]]]
            glyphs[1] = glyphs[0].copy()
        if mode == "suffix":
            at = rng.randrange(6, 10)
            forbidden = set(glyphs[1][at - 1:at + 2])
            glyphs[1][at] = rng.choice([g for g in range(5) if g not in forbidden])
        case = dict(n=5, reader_count=2, ciphertext=glyphs, pattern=pattern)
        expected = {}
        for horizon in (4, 6, 10):
            expected[horizon] = {size: exhaustive(dict(clipped(case, horizon), width=size), group[size])
                                 for size in widths}
        if mode == "suffix":
            if not any(expected[6].values()) or any(expected[10].values()):
                continue
            late_count += 1
        rows.append(dict(name=f"toy-{len(rows):02}", mode=mode, case=case, counts=expected))
        if len(rows) == 12:
            assert late_count == 4
            return rows, widths, {size: len(keys) for size, keys in group.items()}
    raise RuntimeError("Unable to generate 12 brute-force toy tests")


async def toys(deadline):
    examples, sizes, key_counts = toy_panel()
    output = []
    compared = 0
    for toy in examples:
        outcomes = {}
        for horizon, counts in toy["counts"].items():
            verdicts = {}
            for width in [(s, s) for s in sizes] + [(min(sizes), max(sizes))]:
                expected = any(counts[s] for s in range(width[0], width[1] + 1))
                directory = WORK / "toys" / toy["name"] / f"{horizon}-{width[0]}-{width[1]}"
                proof = await prove(toy["case"], width, horizon, directory, Timeline(8, deadline))
                if expected:
                    assert proof["status"] in ("PREFIX_KEY", "FULL_KEY"), proof
                else:
                    assert proof["status"] == "KEYLESS", proof
                verdicts[f"{width[0]}-{width[1]}"] = proof
                compared += 1
            outcomes[horizon] = verdicts
        output.append(dict(toy, comparisons=outcomes))
    checkpoint("TOYS", status="PASS", tests=len(examples), comparisons=compared, keys_by_size=key_counts,
               late_suffix_exclusions=sum(t["mode"] == "suffix" for t in examples), rows=output)


def space_zero(sheet):
    key = sheet["key"]
    witness = dict(q=key["physical"], sites=key["sites"], separator_row=key["row"],
                   plaintext=sheet["plaintext"])
    return rotate(witness, witness["sites"][-1])


def cases(panel):
    chosen = {}
    inputs = {}
    evaluator = {}
    if panel == "pilot":
        sources = {label: (case["ciphertext"], archived_crib(key), size, key, None)
                   for label, case, key, size, _ in opened_dev()}
        n = PILOT_SAMPLE
    else:
        sources = {}
        for label in BOOKS:
            row = read(OUT / f"SHEET-{label}.json")
            witness = space_zero(row)
            sources[label] = row["ciphertext"], archived_crib(witness), row["size"], witness, row["shuffle"]
        n = MAIN_SAMPLE
    for label, (glyphs, opening, width, key, shuffle) in sources.items():
        surviving = sorted(row["id"] for row in read(OUT / f"RANGE-{label}.json")
                           if row["edit"] not in ("truth", "bank") and row["status"] != REFUTED)
        rng = Random(f"{SAMPLE_SEED}/{panel}/{label}")
        ids = rng.sample(surviving, min(n, len(surviving)))
        chosen[label] = dict(sampled=ids, available=len(surviving), requested=n)
        wrongs = {row["id"]: row for row in read(OUT / f"POOL-{label}.json")}
        cribs = [("truth", "truth", opening, glyphs)]
        cribs += [(i, wrongs[i]["edit"], decoded(wrongs[i]["pattern"]), glyphs) for i in ids]
        if shuffle is not None:
            cribs.append(("control", "control", opening, shuffle))
        for name, edit, candidate, ciphertext in cribs:
            tag = sha256(f"{SAMPLE_SEED}/{panel}/{label}/{name}".encode()).hexdigest()[:16]
            test = packet(ciphertext, candidate)
            inputs[tag] = dict(case=test, cap=TRUTH_CAP if name == "truth" else CAP)
            evaluator[tag] = dict(sheet=label, id=name, edit=edit)
            if name == "truth":
                # Physical verification uses the original released numbering.
                assert verify_key(dict(test, pattern=opening, width=width), key)
    return chosen, inputs, evaluator


def protocol(panel, selection, inputs, evaluator):
    name = "PILOT_PROTOCOL" if panel == "pilot" else "PREREG"
    destination = OUT / f"{name}.json"
    assert not destination.exists()
    input_path = OUT / f"{panel.upper()}_INPUTS.json"
    index_path = OUT / f"{panel.upper()}_INDEX.json"
    write(input_path, inputs)
    write(index_path, evaluator)
    builds = read(OUT / "BUILDS.json")
    return checkpoint(name, status="FROZEN", version=VERSION, panel=panel,
                      sizes=SIZES, horizons_and_cpu=LADDER, margin_cpu_s=MARGIN,
                      cap_cpu_s=CAP, truth_cap_cpu_s=TRUTH_CAP, workers=2,
                      later_step_after_pass="No Eye invocation in step 2127",
                      success=dict(pilot=PILOT_BAR, median_main=MAIN_BAR, truth="all survive at planted size",
                                   main_controls="all nine sizes have checked UNSAT"),
                      scope="30 cells per body, synthetic Separator opening triage",
                      checks="Independent LRAT for every eliminated size. Whole-sheet physical replay for any key.",
                      witness="Any prefix assignment must re-encrypt all nine complete bodies before acceptance.",
                      sample_seed=SAMPLE_SEED, input_cases=pin(input_path), selection=selection,
                      case_index=pin(index_path), build_manifest=pin(OUT / "BUILDS.json"),
                      stage1=pin(OUT / "STAGE1.json"), toys=pin(OUT / "TOYS.json"),
                      scripts=[pin(p) for p in sorted((ROOT / "scripts").glob("ct2127_*.py"))
                               if p.name != "ct2127_close.py"], corrected_watchdog="125/3 ns per Mach tick",
                      range_backend=builds["backend"])


def truth_material(label):
    if label in DEV:
        for name, _, key, size, _ in opened_dev():
            if name == label:
                return key, size
    row = read(OUT / f"SHEET-{label}.json")
    return space_zero(row), row["size"]


def key_distance(witness, truth):
    import numpy as np
    from scipy.optimize import linear_sum_assignment

    labels = len(truth["sites"]) - 1
    agree = np.zeros((labels, labels), dtype=np.int32)
    for candidate, planted in zip(witness["plaintext"], truth["plaintext"], strict=True):
        for a, b in zip(candidate, planted, strict=True):
            if a < labels and b < labels:
                agree[a, b] += 1
    assignments = linear_sum_assignment(agree, maximize=True)
    same_spaces = sum(a == b == labels for left, right in zip(witness["plaintext"], truth["plaintext"], strict=True)
                      for a, b in zip(left, right, strict=True))
    return dict(reset_hamming=sum(a != b for a, b in zip(witness["q"], truth["q"], strict=True)),
                move_hamming=sum(a != b for a, b in zip(witness["separator_row"], truth["separator_row"], strict=True)),
                reader_sites_replaced=len(set(witness["sites"]) - set(truth["sites"])),
                text_differences_after_best_nonspace_rename=sum(map(len, truth["plaintext"])) -
                same_spaces - int(agree[assignments].sum()), reencrypted_bodies=len(truth["plaintext"]))


def summary(rows, evaluator):
    cohorts = {}
    for tag, row in rows.items():
        info = evaluator[tag]
        label, name = info["sheet"], info["id"]
        entry = cohorts.setdefault(label, dict(wrongs=[], truth=None, control=None))
        if name in ("truth", "control"):
            entry[name] = dict(status=row["status"], cpu_s=row["cpu_s"], eliminated=row["eliminated"])
        else:
            entry["wrongs"].append(dict(id=name, edit=info["edit"], status=row["status"], cpu_s=row["cpu_s"],
                                        eliminated=row["eliminated"]))
    wrong = [row for entry in cohorts.values() for row in entry["wrongs"]]
    rungs = ["joint-42", "joint-68", "joint-full", "fixed-full"]
    curves = {name: dict(newly_refuted=0, new_checked_sizes=0, cpu_s=0, cap_reasons={}) for name in rungs}
    fixed_caps = Counter()
    for tag, row in rows.items():
        if evaluator[tag]["id"] in ("truth", "control"):
            continue
        previous = set()
        for attempt in row["attempts"]:
            stats = curves[attempt["rung"]]
            stats["cpu_s"] += attempt["cpu_s"]
            if attempt["status"] == "KEYLESS":
                updated = previous | set(attempt["sizes"])
                stats["new_checked_sizes"] += len(updated - previous)
                stats["newly_refuted"] += len(updated) == len(SIZES) and len(previous) < len(SIZES)
                previous = updated
            if reason := attempt.get("reason"):
                stats["cap_reasons"][reason] = stats["cap_reasons"].get(reason, 0) + 1
                if attempt["rung"] == "fixed-full":
                    fixed_caps[attempt["sizes"][0]] += 1
    for entry in cohorts.values():
        values = entry["wrongs"]
        entry.update(tested=len(values), refuted=sum(row["status"] == "REFUTED" for row in values),
                     mean_cpu_s=fmean(r["cpu_s"] for r in values) if values else None)
    tested = len(wrong)
    return dict(cohorts=cohorts, wrong_tested=tested, wrong_refuted=sum(w["status"] == "REFUTED" for w in wrong),
                median_refuted_fraction=median(e["refuted"] / e["tested"] for e in cohorts.values() if e["tested"])
                if tested else None,
                wrong_mean_cpu_s=fmean(w["cpu_s"] for w in wrong) if tested else None,
                wrong_median_cpu_s=median(w["cpu_s"] for w in wrong) if tested else None,
                curve=curves, fixed_caps_by_size=dict(fixed_caps))


async def campaign(panel, deadline):
    selected, inputs, index = cases(panel)
    frozen = protocol(panel, selected, inputs, index)
    name = panel.upper()
    output = OUT / f"{name}_OUTPUTS.json"
    progress_path = WORK / f"{panel}-progress.json"
    work = WORK / panel
    truth_first = [tag for tag in inputs if index[tag]["id"] == "truth"]
    rest = [tag for tag in inputs if tag not in truth_first]
    Random(f"{SAMPLE_SEED}/{panel}/dispatch").shuffle(rest)
    remaining = iter(truth_first + rest)
    receipts = {}
    truth_bug = None

    async def consume():
        nonlocal truth_bug
        for tag in remaining:
            if awake() >= deadline or truth_bug:
                return
            spec = inputs[tag]
            folder = work / tag
            row = await solve(spec["case"], folder, spec["cap"], deadline,
                              lambda state: write(folder / "progress.json", state))
            receipts[tag] = row
            write(progress_path, receipts)
            print(name, tag, row["status"], row["cpu_s"], flush=True)
            info = index[tag]
            if info["id"] == "truth":
                _, size = truth_material(info["sheet"])
                if size in row["eliminated"] or row["status"] == "REFUTED":
                    truth_bug = dict(info, planted_size=size, result=row)
                    checkpoint(f"{name}_SOUNDNESS_BUG", status="STOPPED", failure=truth_bug)
                    raise RuntimeError(f"Checked proof excludes a real key: {info['sheet']} at {size}")

    # Each coroutine holds one proof slot. The controller runs all Python work
    # on one thread and holds at most two native single-threaded children.
    try:
        async with asyncio.TaskGroup() as group:
            group.create_task(consume())
            group.create_task(consume())
    finally:
        by_tag = {}
        for tag, row in receipts.items():
            plain = row.copy()
            if row["witness"]:
                plain["full_key"] = read(pinned(row["witness"]))
            by_tag[tag] = plain
        write(output, by_tag)
    checkpoint(f"{name}_SEAL", status="SEALED", outputs=pin(output), expected=len(inputs),
               observed=len(receipts), frozen_protocol=frozen["version"])
    stats = summary(receipts, index)
    wrong_keys = {}
    for tag, row in receipts.items():
        info = index[tag]
        if row["status"] == "KEY" and info["id"] not in ("truth", "control"):
            witness = read(pinned(row["witness"]))
            truth, _ = truth_material(info["sheet"])
            wrong_keys[tag] = dict(info, **key_distance(witness, truth), found_size=row["witness_size"])
    true_count = sum(entry["truth"] is not None and entry["truth"]["status"] in ("OPEN", "KEY")
                     for entry in stats["cohorts"].values())
    complete = len(receipts) == len(inputs) and all(row["status"] not in ("AWAKE_LIMIT", "CPU_OVERRUN")
                                                   for row in receipts.values())
    controls_refuted = sum(entry["control"] is not None and entry["control"]["status"] == "REFUTED"
                           for entry in stats["cohorts"].values())
    fraction = stats["wrong_refuted"] / stats["wrong_tested"] if stats["wrong_tested"] else 0
    main_fraction = stats["median_refuted_fraction"] or 0
    passed = complete and true_count == len(selected) and (
        fraction >= PILOT_BAR if panel == "pilot" else main_fraction >= MAIN_BAR and controls_refuted == len(selected))
    checkpoint(name, status="PASS" if passed else "FAIL" if complete else "INCOMPLETE",
               truth_survives=true_count, truth_expected=len(selected), controls_refuted=controls_refuted,
               controls_expected=len(selected) if panel == "main" else 0, wrong_keys=wrong_keys,
               wrong_refuted_fraction=fraction, cases_complete=len(receipts), cases_expected=len(inputs), **stats)
    return passed


async def main(command):
    if command == "toys":
        deadline = stage("TOY", 420)
        await toys(deadline)
        return
    assert read(OUT / "STAGE1.json")["status"] in ("PASS", "AWAKE_LIMIT")
    assert read(OUT / "TOYS.json")["status"] == "PASS"
    for spec in read(OUT / "BUILDS.json")["builds"].values():
        pinned(spec)
    for spec in read(OUT / "CS2122_SOURCE_AUDIT.json")["sources"]:
        pinned(spec)
    deadline = stage("STAGE2")
    passed = await campaign("pilot", deadline)
    if passed:
        check(deadline)
        checkpoint("MAIN_START", status="RUNNING", deadline_awake=deadline, free_bytes=check(deadline))
        passed = await campaign("main", deadline)
    checkpoint("STAGE2", status="PASS" if passed else "STOPPED",
               main_started=(OUT / "MAIN_START.json").exists())


if __name__ == "__main__":
    setup()
    assert len(sys.argv) == 2 and sys.argv[1] in ("toys", "run")
    try:
        asyncio.run(main(sys.argv[1]))
    except Exception as error:
        label = "TOY_ERROR" if sys.argv[1] == "toys" else "STAGE2_ERROR"
        checkpoint(label, status="STOPPED", reason=f"{type(error).__name__}: {error}")
        raise
