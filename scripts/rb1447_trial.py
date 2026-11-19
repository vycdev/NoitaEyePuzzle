"""Freeze and grade the timed practice stages once exactness passes."""
from hashlib import sha256
import argparse
import math
import random
import shutil
import subprocess

from lb1394_common import GIB, ROOT, FLOOR, load, pin, rows, select_r2, verify_pin, write
from pt1436_gate import need, physical, unpack
from rb1447_run import (BASE, CASES, HISTORY, LIMITS, NULL, OUT, PREVIOUS, WORK,
                        call, checked, checkpoint, children, old4, output, runtime, table, watch)

PROTOCOL = OUT / "PROTOCOL.json"
PILOT_CAP = 600
SHUFFLE_SEED = 14470446
MIN_CORRECT = 1007
BITE_FRACTION = .30
VALIDATION_CASES = ("EN_a", "fi0")
HARD_CASES = ("EN_c", "en1")
HISTORICAL_TAGS = dict(EN_a="S1_EN_a", EN_c="S2_EN_c", en1="S2_en1", fi0="S1_fi0", gate_null="S1_gate_null")


def begin(stage):
    checkpoint(f"{stage}_START")
    need(watch.elapsed() < watch.HARD - watch.CLOSEOUT, "No remaining awake time")
    need(shutil.disk_usage(ROOT).free >= 6*GIB, "6 GiB disk floor")


def freeze():
    begin("FREEZE")
    exact = ("STAGE0", "STAGE1_REPLAY", "PLANT_PROBES", "TOYS")
    need(all((OUT / f"{name}.json").exists() for name in exact), "Incomplete exactness checks")
    need(all(load(OUT / f"{name}.json")["pass_"] for name in exact[:2]), "Replay check failed")

    path = WORK / "inputs/shuffle.txt"
    perm = list(range(27))
    random.Random(SHUFFLE_SEED).shuffle(perm)
    path.write_text(" ".join(map(str, perm)) + "\n")
    previous = load(HISTORY / "PROTOCOL.json")
    inputs = {}
    for case in (*CASES, NULL):
        tag = HISTORICAL_TAGS[case]
        spec = previous["cases"][case]
        inputs[case] = dict(packet=pin(PREVIOUS / f"inputs/{tag}.txt"), truth=spec["witness"],
                            original_grade=pin(PREVIOUS / f"runs/{tag}.grade.json"),
                            native_history=pin(PREVIOUS / f"runs/{tag}.json"),
                            language=spec["language"], cap=LIMITS[case])
    write(PROTOCOL, dict(
        model="Synthetic L1249, 29 cards, 27 letters, supplied readers, names and moves unknown",
        binary=pin(WORK / "fast"), source=pin(WORK / "fast.cpp"),
        scripts=[pin(ROOT / "scripts" / name) for name in (
            "rb1447_bound.h", "rb1447_probe.h", "rb1447_build.py", "rb1447_run.py",
            "rb1447_oracle.py", "rb1447_trial.py")],
        preflight=[pin(OUT / f"{name}.json") for name in exact],
        original_protocol=pin(HISTORY / "PROTOCOL.json"),
        original_binary=pin(BASE / "fast"), inputs=inputs,
        incumbent_practice={"C1": "2/4 at 3/8", "apparent_limit": "time with no beam evictions on the two misses"},
        selection=previous["selector"],
        framing=dict(prefixes=previous["prefixes"], known=385, total=1027, messages=9),
        width=dict(nominal=20000, effective=3911),
        floor=FLOOR, compare="strictly below floor after an upward floating-point margin",
        shuffled_table=dict(permutation=perm, seed=SHUFFLE_SEED, file=pin(path),
                           shift="Relabel every symbol in the scored 1- to 4-letter ngrams. S stays frozen."),
        validation=dict(cases=list(VALIDATION_CASES), cap=1200,
                        rule="Require the same selected C1 and R2 text and key as step 1436."),
        bite=dict(cases=list(HARD_CASES), seconds=PILOT_CAP, counterfactual="One OFF replay per case with both shadows and one plain OFF throughput control per case.",
                  gate="At least 30% of expanded states in one case under the true table, with that planted path alive."),
        panel=dict(cases=[*CASES, NULL, "EN_c SHUFFLED"], caps=LIMITS, required=3,
                   correct_letters=MIN_CORRECT, text_equivalence="Both legal keys replay all nine ciphertexts.",
                   null="C1 abstains and no readable certificate at the frozen floor.",
                   drop_order=["TIE", "SHUFFLED EN_c", "EN_a repeat"]),
        smaller_rung=dict(trigger="3/4 at 3/8", fraction="5/16", caps=LIMITS,
                          rule="Largest remainders, joint total rounding, break equal remainders by message order. Keep 3,911 effective slots. Handoff at lowest passing rung."),
        allowlist="Named 1393/1436 assets and revealed 1430 practice packets under this clone; use the saved step-1400 null port in 1436.",
        max_workers=2, rss_watchdog_bytes=4*GIB, launch_disk_floor=6*GIB, hard_awake_limit=12600,
    ))


def frozen():
    expected = subprocess.check_output(["git", "show", f"origin/main:{PROTOCOL.relative_to(ROOT)}"],
                                       cwd=ROOT, timeout=15)
    need(PROTOCOL.read_bytes() == expected, "Publish the exact protocol on origin/main before timed cases")
    protocol = load(PROTOCOL)
    for item in [protocol["binary"], protocol["source"], protocol["original_binary"],
                 protocol["original_protocol"], protocol["shuffled_table"]["file"],
                 *protocol["scripts"], *protocol["preflight"]]:
        verify_pin(item)
    for spec in protocol["inputs"].values():
        for key in ("packet", "truth", "original_grade", "native_history"):
            if spec[key] is not None:
                verify_pin(spec[key])
    return protocol


def summary(tag, child):
    checked({tag: child})
    native = load(output(tag))
    observation = load(output(tag, ".observation.json"))
    latest, last_popped = None, None
    if observation["tracker"]:
        for data in rows(output(tag, ".expansions.jsonl")):
            if data["truth_rank"] > 0:
                latest = dict(depth=data["truth_depth"], rank=data["truth_rank"])
            if data["truth"]:
                last_popped = data["depth"]
    expanded = native["expanded"]
    return dict(status=native["status"], expanded=expanded, elapsed_seconds=native["elapsed_seconds"],
                nodes_per_second=expanded / native["elapsed_seconds"],
                branch_nodes=native["branch_nodes"], beam_evictions=native["beam_pruned"],
                frontier_width=native["frontier_cap"], frontier_peak=native["frontier_peak"],
                maximum_depth=native["maximum_depth"], planted_last_queued=latest,
                planted_last_popped=last_popped, planted_eviction_depth=observation["truth_pruned_depth"],
                certificates=native["distinct_texts"], child=child,
                pruning=load(output(tag, ".rb.json")) if output(tag, ".rb.json").exists() else None)


def worst_score(text, crib, scores):
    return min(old4([body], [known], scores) for body, known in zip(text, crib, strict=True))


def grade(tag, case, cap, child, plan, *, shuffled=False):
    result = summary(tag, child)
    packet_path = WORK / "inputs" / f"{tag}.txt"
    packet = unpack(packet_path)
    spec = plan["inputs"][case]
    perm = plan["shuffled_table"]["permutation"] if shuffled else None
    scores = table(spec["language"])
    target = physical(load(ROOT / spec["truth"]["path"]), packet) if spec["truth"] else None
    meta_path = output(tag, ".certificates.jsonl")
    all_meta = list(rows(meta_path))
    need(len(all_meta) == result["certificates"] and
         all(row["rank"] == i for i, row in enumerate(all_meta, 1)), "Incorrect native certificate log")
    meta = {row["rank"]: row for row in all_meta if row["seconds"] <= cap}
    top = sorted(meta.values(), key=lambda row: (-row["S"], row["rank"]))[:20]
    retained = {row["rank"]: row["witness"] for row in rows(output(tag, ".texts.jsonl"))}
    candidates = {}
    for rank in retained.keys() & meta.keys():
        w = retained[rank]
        text = physical(w, packet)
        row = meta[rank]
        score_text = [[perm[x] for x in body] for body in w["plaintext"]] if perm else w["plaintext"]
        score = old4(score_text, packet["crib"], scores)
        need(sha256(text).hexdigest() == row["text_sha256"] and row["S"] == w["S_unknown_mean"]
             and abs(score-row["old4"]) < 1e-10, f"{tag}: physical witness or score disagrees")
        correct = sum(x == y for x, y in zip(text, target, strict=True)) if target is not None else None
        candidates[rank] = (dict(row, correct=correct, legal_all_nine=True,
                                 ciphertext_equivalent=target is not None), text)
    need(all(row["rank"] in candidates for row in top), f"{tag}: top 20 certificate witness missing")
    readable = sum(row["old4"] >= FLOOR for row in meta.values())
    r2 = select_r2([candidates[row["rank"]] for row in top])
    r0 = candidates[top[0]["rank"]][0] if top else None
    if r0:
        text = retained[r0["rank"]]["plaintext"]
        score_text = [[perm[x] for x in body] for body in text] if perm else text
        worst = worst_score(score_text, packet["crib"], scores)
        guard = plan["selection"]["worst_message"][spec["language"]]
        if (r0["old4"] < FLOOR or worst < guard or
            (len(top) > 1 and r0["S"]-top[1]["S"] <= plan["selection"]["r0_margin"])):
            r0 = None
    c1 = r2 or r0
    for selection in (r2, r0):
        if selection:
            witness_path = output(tag, f".selected_{selection['rank']}.json")
            write(witness_path, retained[selection["rank"]])
            selection["witness"] = pin(witness_path)
    best = max((x[0]["correct"] for x in candidates.values()), default=None) if target else None
    selected = c1["correct"] if c1 else None
    passed = selected is not None and selected >= MIN_CORRECT
    if passed:
        link = "passed"
    elif target is None:
        link = "null abstained" if c1 is None and not readable else "null yielded readable text or C1 returned"
    elif best is not None and best >= MIN_CORRECT:
        link = "selection"
    elif result["planted_eviction_depth"] >= 0 or result["pruning"] and result["pruning"]["planted_pruned"]:
        link = "planted branch dropped"
    elif result["status"] == "CAPPED":
        link = "time"
    else:
        link = "no threshold certificate"
    inputs = [pin(packet_path)]
    artifacts = [pin(output(tag, suffix)) for suffix in ("", ".certificates.jsonl", ".texts.jsonl",
                 ".expansions.jsonl", ".rb.json", ".observation.json") if output(tag, suffix).exists()]
    return dict(result, practice_case=case, budget=cap, C1=c1, R2=r2, guarded_R0=r0,
                success=passed, selected_correct=selected, best_correct=best, link=link,
                best_exact_max=best == 1027 or len(meta) == len(candidates),
                certificates=len(meta), readable_certificates=readable,
                null_clean=(c1 is None and not readable) if target is None else None,
                inputs=inputs, artifacts=artifacts)


def validation():
    begin("VALIDATION")
    plan = frozen()
    calls = []
    for case in VALIDATION_CASES:
        tag = f"validate_{case}"
        source = runtime(case, tag, LIMITS[case])
        calls.append(call(tag, source, LIMITS[case], flags=("--r2-prune",)))
    done = children(calls)
    grades = {}
    passed = True
    for case in VALIDATION_CASES:
        tag = f"validate_{case}"
        current = grade(tag, case, LIMITS[case], done[tag], plan)
        expected = load(ROOT / plan["inputs"][case]["original_grade"]["path"])
        same = {}
        for name in ("C1", "R2"):
            before, after = expected[name], current[name]
            same[name] = (before is None and after is None) or (
                before is not None and after is not None
                and before["text_sha256"] == after["text_sha256"]
                and load(ROOT / before["witness"]["path"]) == load(ROOT / after["witness"]["path"]))
        true_cut = current["pruning"]["planted_pruned"]
        passed = passed and all(same.values()) and not true_cut
        historical = load(ROOT / plan["inputs"][case]["native_history"]["path"])
        baseline_rate = historical["expanded"] / historical["elapsed_seconds"]
        old_meta = PREVIOUS / "runs" / f"{HISTORICAL_TAGS[case]}.json.certificates.jsonl"
        clearing = {row["text_sha256"] for row in rows(old_meta)
                    if row["old4"] >= FLOOR and row["seconds"] <= LIMITS[case]}
        now = {row["text_sha256"] for row in rows(output(tag, ".certificates.jsonl"))
               if row["old4"] >= FLOOR and row["seconds"] <= LIMITS[case]}
        grades[case] = dict(current, identical_selection=same,
                            historical_OFF_nodes_per_second=baseline_rate,
                            same_floor_clearing_set=now == clearing,
                            missing_floor_clearing=len(clearing - now), new_floor_clearing=len(now - clearing))
    checkpoint("VALIDATION", pass_=passed, cases=grades)
    need(passed, "PRUNE did not reproduce both selected practice certificates")


def observe_shadow(tag, run):
    pending = {}
    depths = {}
    truth_cut = [0, 0]
    early_bounds = [math.inf, -math.inf]
    shadow_early_bounds = [math.inf, -math.inf]
    trace = output(tag, ".rb.tsv")
    for line in trace.open():
        fields = line.split()
        if fields[0] == "e":
            serial, depth, decided = map(int, fields[1:4])
            real_bound, shuffled_bound = map(float, fields[4:6])
            real, shuffled, truth = map(int, fields[6:])
            pending[serial] = depth, decided, (real, shuffled), (real_bound, shuffled_bound)
            record = depths.setdefault(depth, dict(expanded=0, decided_hidden=0, max_decided_hidden=0,
                                   cut_enqueued=[0, 0], direct=[0, 0], inherited=[0, 0],
                                   min_bound=[None, None], max_bound=[None, None]))
            for arm, mark in enumerate((real, shuffled)):
                record["cut_enqueued"][arm] += mark == 1
                truth_cut[arm] += truth and mark == 1
        elif fields[0] == "x":
            depth, decided, marks, bounds = pending.pop(int(fields[2]))
            record = depths[depth]
            record["expanded"] += 1
            record["decided_hidden"] += decided
            record["max_decided_hidden"] = max(record["max_decided_hidden"], decided)
            for arm, mark in enumerate(marks):
                record["direct"][arm] += mark == 1
                record["inherited"][arm] += mark == 2
                if mark == 2:
                    continue
                lo, hi = record["min_bound"], record["max_bound"]
                lo[arm] = bounds[arm] if lo[arm] is None else min(lo[arm], bounds[arm])
                hi[arm] = bounds[arm] if hi[arm] is None else max(hi[arm], bounds[arm])
                if 6 <= depth <= 8:
                    span = early_bounds if arm == 0 else shadow_early_bounds
                    span[0], span[1] = min(span[0], bounds[arm]), max(span[1], bounds[arm])
        else:
            raise ValueError(f"Unexpected R2 trace record {fields[0]}")
    need(sum(x["expanded"] for x in depths.values()) == run["expanded"],
         "OFF expansion counts and shadow trace differ")
    covered = [sum(r["direct"][arm] + r["inherited"][arm] for r in depths.values())
               for arm in range(2)]
    return dict(arms=["PRUNE", "SHUFFLED"], expanded_covered=covered,
                expanded_fraction=[x / run["expanded"] for x in covered],
                planted_cuts=truth_cut, max_decided_hidden=max(r["max_decided_hidden"] for r in depths.values()),
                depth_6_to_8_bounds=[early_bounds if early_bounds[0] < math.inf else None,
                                    shadow_early_bounds if shadow_early_bounds[0] < math.inf else None],
                depths=depths, trace=pin(trace), **run)


def same_prefix(left, right):
    count = 0
    with left.open("rb") as a, right.open("rb") as b:
        for x, y in zip(a, b):
            need(x == y, f"OFF instrumentation changed branch {count+1}")
            count += 1
    return count


def bite():
    begin("STAGE2")
    plan = frozen()
    need(load(OUT / "VALIDATION.json")["pass_"], "PRUNE failed the two validation controls")
    permutation = ROOT / plan["shuffled_table"]["file"]["path"]
    calls = []
    for arm in ("shadow", "off"):
        for case in HARD_CASES:
            tag = f"bite_{arm}_{case}"
            source = runtime(case, tag, PILOT_CAP)
            flags = ("--r2-shadow", "--r2-permutation", permutation) if arm == "shadow" else ()
            calls.append(call(tag, source, PILOT_CAP, binary=WORK / "fast" if flags else BASE / "fast",
                              flags=flags))
    done = children(calls)
    grades = {}
    for case in HARD_CASES:
        shadow_tag, off_tag = f"bite_shadow_{case}", f"bite_off_{case}"
        shadow = summary(shadow_tag, done[shadow_tag])
        observed = observe_shadow(shadow_tag, shadow)
        off = summary(off_tag, done[off_tag])
        matched = same_prefix(output(shadow_tag, ".expansions.jsonl"),
                              output(off_tag, ".expansions.jsonl"))
        need(matched >= 150, "Too few common OFF branch records")
        grades[case] = dict(shadow=observed, OFF=off, identical_branch_records=matched)
    success = any(r["shadow"]["expanded_fraction"][0] >= BITE_FRACTION
                  and not r["shadow"]["planted_cuts"][0]
                  and r["shadow"]["planted_eviction_depth"] == -1 for r in grades.values())
    checkpoint("STAGE2", pass_=success, cases=grades,
               failing_link=None if success else "Too few OFF expansions are provably below the R2 floor.")


def panel():
    begin("STAGE3")
    plan = frozen()
    need(load(OUT / "STAGE2.json")["pass_"], "The 30% bite gate must pass before the panel")
    permutation = ROOT / plan["shuffled_table"]["file"]["path"]
    done, calls = {}, []
    for label in (*HARD_CASES, "fi0", NULL, "EN_a", "SHUFFLED"):
        case = "EN_c" if label == "SHUFFLED" else label
        tag = f"panel_{label}"
        if label in ("EN_a", "SHUFFLED") and watch.elapsed() + 3600 + LIMITS[case] > watch.HARD - watch.CLOSEOUT:
            done[label] = {"skipped": "reserve for required panel and lower-rung cases"}
            continue
        source = runtime(case, tag, LIMITS[case])
        flags = ("--r2-prune",)
        if label == "SHUFFLED":
            flags += ("--r2-permutation", permutation)
        calls.append(call(tag, source, LIMITS[case], flags=flags))
    receipts = children(calls)
    for tag, child in receipts.items():
        label = tag.removeprefix("panel_")
        case = "EN_c" if label == "SHUFFLED" else label
        done[label] = grade(tag, case, LIMITS[case], child, plan, shuffled=label == "SHUFFLED")
    if "skipped" in done["EN_a"]:
        done["EN_a"] = dict(load(OUT / "VALIDATION.json")["cases"]["EN_a"],
                            carried_from_validation=True)
    count = sum(done[case]["success"] for case in CASES)
    checkpoint("STAGE3", pass_=count >= 3 and done[NULL]["null_clean"],
               C1=f"{count}/4", cases=done)


def reduced_packet(case, source, plan):
    from lb1394_common import LENGTHS, READERS

    spec = plan["inputs"][case]
    original = unpack(ROOT / spec["packet"]["path"])
    planted = load(ROOT / spec["truth"]["path"])
    portions = [divmod(length * 5, 16) for length in LENGTHS]
    known = [quotient for quotient, _ in portions]
    missing = round(sum(LENGTHS)*5/16) - sum(known)
    for b in sorted(range(len(known)), key=lambda i: (-portions[i][1], i))[:missing]:
        known[b] += 1
    from cr1413_common import trajectory_graph

    ciphertext = original["ciphertext"]
    cribs = [pt[:limit] + [-1]*(len(pt)-limit)
             for pt, limit in zip(planted["plaintext"], known, strict=True)]
    states, edges, observations = trajectory_graph(ciphertext, cribs, READERS)
    bodies = [row for ct, crib in zip(ciphertext, cribs, strict=True) for row in ((len(ct),), ct, crib)]
    path = WORK / "inputs" / f"{source}.txt"
    blank = (-1,)*29
    lines = [(29, 27, 4, LIMITS[case], 0, 1436, 0), *([blank]*28),
             (len(states), len(edges), len(observations)), *edges, *observations, (0,), (9,), *bodies]
    lm, keepall, bank, s_table, _, tracker, expansion_limit, mode = original["options"]
    lines += [(lm,), (keepall,), (bank,), (s_table,), (3911,), (tracker, expansion_limit, mode)]
    path.write_text("".join(" ".join(map(str, line)) + "\n" for line in lines))
    return path


def lower():
    begin("STAGE4")
    plan = frozen()
    panel_results = load(OUT / "STAGE3.json")
    need(panel_results["pass_"], "3/8 plus clean null must pass before 5/16")
    calls = []
    for case in CASES:
        tag = f"lower_{case}"
        source = reduced_packet(case, tag, plan)
        calls.append(call(tag, source, LIMITS[case], flags=("--r2-prune",)))
    done = children(calls)
    grades = {case: grade(f"lower_{case}", case, LIMITS[case], done[f"lower_{case}"], plan)
              for case in CASES}
    count = sum(row["success"] for row in grades.values())
    rung = "5/16" if count >= 3 else "3/8"
    checkpoint("STAGE4", C1=f"{count}/4", cases=grades, recommended_rung=rung,
               comparison={"historical_OFF_3_8": "2/4", "PRUNE_3_8": panel_results["C1"]})
    (OUT / "HANDOFF.md").write_text(f"""# R2BOUND fresh gate handoff

The lowest passing revealed practice rung was {rung}. The separate 3/8 test
returned {panel_results['C1']} under C1 with a clean step-1400 null. The 5/16 test
returned {count}/4. [Protocol](PROTOCOL.json) · [3/8](STAGE3.json) · [5/16](STAGE4.json)

Lane 3 can package a sealed fresh gate after the current long job is graded.
Use the pinned PRUNE build, original priorities and S/old4 tables, the fixed
−2.46 floor and the 20-certificate C1 selector. Prepare four new plants with
the selected prefix fraction and a matched null. Freeze inputs and the common
2,400-second per-case cap before generating plants. Seal every output before revealing
answers. Require three of four at 1,007/1,027 with both legal keys independently
replaying all nine messages, and an abstaining null with zero readable certificates.
""")


def main():
    choices = dict(freeze=freeze, validation=validation, bite=bite, panel=panel, lower=lower)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=choices)
    args = parser.parse_args()
    watch.setup()
    choices[args.stage]()


if __name__ == "__main__":
    main()
