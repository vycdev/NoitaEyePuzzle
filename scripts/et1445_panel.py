"""Run and grade the published synthetic copy-tie comparison."""
import argparse
from functools import lru_cache
from hashlib import sha256
import subprocess

from et1445_inputs import ties_hold
from et1445_run import (CASES, MIN_CORRECT, NULL, OUT, PLAN, WIDTH, WORK, WRAP,
                        endpoint, native, require_phase, run_call, setup, stream, verified, watch)
from lb1394_common import FLOOR, ROOT, load, pin, rows, select_r2, write
from pt1436_gate import need, physical, unpack
from pt1436_practice import old4_table


def published():
    require_phase("FREEZE")
    original = subprocess.check_output(["git", "show", f"origin/main:{PLAN.relative_to(ROOT)}"],
                                       timeout=15)
    need(original == PLAN.read_bytes(), "Publish the exact pre-pilot freeze first")
    plan = load(PLAN)
    for spec in [plan["engine"], plan["tie_receipt"], plan["plant_receipt"], plan["null"],
                 *plan["sources"], *plan["prerequisites"], plan["selector"]["r2"],
                 plan["selector"]["guard"]]:
        verified(spec)
    return plan


@lru_cache(maxsize=2)
def lm(lang):
    return old4_table(lang)


def worst_message(lang, crib, bodies):
    table = lm(lang)
    modulus = 27**4
    offsets = [sum(27**k for k in range(1, order)) for order in range(1, 5)]
    means = []
    for mask, body in zip(crib, bodies, strict=True):
        code, total, count = 0, 0.0, 0
        for i, letter in enumerate(body):
            code = (27 * code + letter) % modulus
            if mask[i] < 0:
                total += table[offsets[min(i, 3)] + code]
                count += 1
        if count:
            means.append(total / count)
    return min(means, default=0.0)


def scored_ties(job, packet):
    if not job["ties"]:
        return []
    numbers = iter(map(int, verified(job["ties"]).read_text().split()))
    count = next(numbers)
    classes = [[(next(numbers), next(numbers)) for _ in range(next(numbers))]
               for _ in range(count)]
    need(next(numbers, None) is None and
         all(packet["crib"][b][t] < 0 for group in classes for b, t in group),
         "Residual tie file mixes known and hidden positions")
    return classes


def prefixes_match(key, case):
    return all(x < 0 or x == y for row, body in zip(case["crib"], key["plaintext"], strict=True)
               for x, y in zip(row, body, strict=True))


def grade(tag, job, timing, plan):
    details = {k: job[k] for k in ("arm", "rung", "case", "cap", "section", "clues")}
    if timing.get("returncode") != 0 or timing.get("watchdog"):
        return dict(details, status="CHILD_INCOMPLETE", timing=timing, link="child watchdog or launch block")
    result = endpoint(tag, timing)
    packet = unpack(verified(job["input"]))
    target = (load(verified(plan["plants"][job["case"]]["planted"]))
              if job["case"] != NULL else None)
    ties = scored_ties(job, packet)
    compatible = target is not None and prefixes_match(target, packet) and ties_hold(target["plaintext"], ties)
    truth = None
    if target is not None:
        if compatible:
            truth = physical(target, packet)
        else:
            blank = [[-1] * len(row) for row in packet["crib"]]
            truth = physical(target, dict(packet, crib=blank))
    truth_digest = sha256(truth).hexdigest() if truth is not None else None

    metadata = list(rows(stream(tag, "certificates.jsonl")))
    need(len(metadata) == result["distinct_texts"] and
         all(row["rank"] == i for i, row in enumerate(metadata, 1)), f"{tag}: certificate log mismatch")
    eligible = {row["rank"]: row for row in metadata if row["seconds"] <= job["cap"]}
    ranked = sorted(eligible.values(), key=lambda row: (-row["S"], row["rank"]))[:20]
    selected_text, selected_rows, validated, best = {}, {}, 0, None
    exact_found = truth is not None and any(row["text_sha256"] == truth_digest for row in eligible.values())
    if exact_found:
        best = len(truth)
    retained = {row["rank"]: row["witness"] for row in rows(stream(tag, "texts.jsonl"))}
    for rank in eligible.keys() & retained.keys():
        witness = retained[rank]
        plain = physical(witness, packet)
        need(ties_hold(witness["plaintext"], ties), f"{tag}: witness violates a supplied equality")
        record = eligible[rank]
        need(sha256(plain).hexdigest() == record["text_sha256"] and witness["S_unknown_mean"] == record["S"],
             f"{tag}: witness and native certificate metadata disagree")
        correct = sum(x == y for x, y in zip(plain, truth, strict=True)) if truth is not None else None
        if correct is not None:
            best = correct if best is None else max(correct, best)
        selected_rows[rank] = dict(record, correct=correct, reencrypted_nine=True,
                                   equivalence=truth is not None)
        selected_text[rank] = plain
        validated += 1

    need(all(row["rank"] in selected_rows for row in ranked), f"{tag}: C1 top twenty not fully retained")
    r2 = select_r2([(selected_rows[row["rank"]], selected_text[row["rank"]]) for row in ranked])
    r0 = selected_rows[ranked[0]["rank"]] if ranked else None
    if r0:
        selector = plan["selector"]
        worst = worst_message(job["language"], packet["crib"], retained[r0["rank"]]["plaintext"])
        worst_floor = selector["worst_message"][job["language"]]
        r0.update(worst_message=worst, worst_message_floor=worst_floor)
        if (r0["old4"] < FLOOR or worst < worst_floor or
                (len(ranked) >= 2 and r0["S"] - ranked[1]["S"] <= selector["r0_margin"])):
            r0 = None
    c1 = r2 or r0
    if c1:
        output = WORK / "runs" / f"{tag}.selected.json"
        write(output, retained[c1["rank"]])
        c1["witness"] = pin(output)

    depth = load(stream(tag, "depth.json"))
    observation = load(stream(tag, "observation.json"))
    early = load(stream(tag, "ties.json"))
    readable = sum(row["old4"] >= FLOOR for row in eligible.values())
    passed = c1 is not None and truth is not None and c1["correct"] >= MIN_CORRECT
    if passed:
        link = "passed"
    elif target is None:
        link = "clean null" if c1 is None and readable == 0 else "null produced a readable-score certificate or C1 choice"
    elif not compatible:
        link = "wrong ties rule out the planted key"
    elif best is not None and best >= MIN_CORRECT:
        link = "C1 selection"
    elif observation["truth_pruned_depth"] >= 0:
        link = "planted branch evicted"
    elif result["status"] == "CAPPED":
        link = "time cap before a threshold certificate"
    elif result["status"] == "UNSAT":
        link = "constraints infeasible"
    else:
        link = "search ended below the threshold"
    if result["status"] != "UNSAT" or result["frontier_cap"]:
        need(result["frontier_cap"] == WIDTH, f"{tag}: beam width differs from freeze")
    return dict(details, timing=timing, status=result["status"], link=link, pass_98=passed,
                certificates=len(eligible), readable_score_certificates=readable,
                independently_replayed=validated, best_correct=best,
                best_is_exact_max=validated == len(eligible) or exact_found,
                C1=c1, R2=r2, guarded_R0=r0, selector="R2" if r2 else "guarded R0" if r0 else None,
                depth=depth, early=early, observation=observation,
                null_clean=c1 is None and readable == 0 if job["section"] == "shuffled" else None,
                planted_satisfies_arm=compatible if target is not None else None,
                native={k: result[k] for k in ("expanded", "enqueued", "frontier_cap", "frontier_peak",
                                             "beam_pruned", "root_consistent", "elapsed_seconds")},
                output=pin(native(tag)))


def execute(plan, tags):
    jobs = plan["jobs"]
    calls = []
    results = {}
    for tag in tags:
        job = jobs[tag]
        if "precheck" in job:
            results[tag] = dict(status="UNSAT_PRECHECK", C1=None, certificates=0, pass_98=False,
                                null_clean=True, link=job["precheck"])
            continue
        args = dict(ties=verified(job["ties"]) if job["ties"] else None)
        calls.append(run_call(tag, verified(job["input"]), job["cap"], **args))
    timings = watch.children(calls)
    for tag, _, _ in calls:
        results[tag] = grade(tag, jobs[tag], timings[tag], plan)
    return results


def common_branch_prefix(left, right):
    same = 0
    with stream(left, "expansions.jsonl").open("rb") as a, stream(right, "expansions.jsonl").open("rb") as b:
        for first, second in zip(a, b):
            if first != second:
                return dict(identical_complete_records=same, first_difference=same + 1)
            same += 1
    return dict(identical_complete_records=same, first_difference=None)


def pilot():
    plan = published()
    tags = plan["pilot"]["jobs"]
    watch.checkpoint("STAGE2_BEGIN", jobs=tags)
    if watch.elapsed() + 2 * (plan["pilot"]["seconds"] + WRAP) > watch.HARD - watch.CLOSEOUT:
        tags = tags[:2]
    results = execute(plan, tags)
    off = results[tags[0]]
    need(off.get("depth") is not None, "OFF pilot did not finish its declared attempt")
    off_depth = off["depth"]["enqueued"]
    qualified = {}
    for tag in tags[1:]:
        row = results[tag]
        if row.get("depth") is None:
            continue
        cert, depth = row["certificates"] > 0, row["depth"]["enqueued"]
        if cert or depth > off_depth:
            qualified[tag] = (cert, depth, row["arm"] == "PRE")
    winner = results[max(qualified, key=qualified.get)]["arm"] if qualified else None
    common = {tag: common_branch_prefix(tags[0], tag) for tag in tags[1:] if results[tag].get("depth")}
    watch.checkpoint("STAGE2", status="PASS", results=results, same_work_prefix=common,
                     winner=winner, go=winner is not None,
                     dropped=sorted(set(plan["pilot"]["jobs"]) - set(tags)))


def passes(rows):
    return sum(bool(row.get("pass_98")) for row in rows.values())


def panel():
    plan = published()
    require_phase("STAGE2")
    pilot_receipt = load(OUT / "STAGE2.json")
    if not pilot_receipt["go"]:
        watch.checkpoint("STAGE3", status="SKIPPED", reason="Frozen pilot condition failed")
        return
    mode = pilot_receipt["winner"].lower()
    watch.checkpoint("STAGE3_BEGIN", arm=mode)
    results, rungs, remaining_drops = {}, {}, []
    passing = None

    def rung_jobs(rung, selected_arm):
        return [f"panel_{selected_arm}_{rung}_{tag}" for tag in CASES]

    off_tags, first = rung_jobs("1_4", "off"), rung_jobs("1_4", mode)
    initial = execute(plan, first + off_tags)
    results.update(initial)
    rungs["1_4"] = passes({tag: initial[tag] for tag in first})
    off_score = passes({tag: initial[tag] for tag in off_tags})
    watch.checkpoint("RUNG_1_4", arm=mode, tied=rungs["1_4"], off=off_score, results=initial)
    last = "1_4"
    if rungs[last] >= 3:
        passing = last
        subsequent = ["1_8", "0"] if mode == "dyn" else ["1_8"]
    else:
        subsequent = ["3_8"]

    for rung in subsequent:
        # Reserve two capped batches for all three controls. Drop the lower
        # rungs together if a complete rung and controls cannot fit.
        budget = 4 * (plan["panel"]["seconds"] + WRAP)
        if watch.elapsed() + budget > watch.HARD - watch.CLOSEOUT:
            remaining_drops.extend(subsequent[subsequent.index(rung):])
            break
        picked = execute(plan, rung_jobs(rung, mode))
        results.update(picked)
        rungs[rung] = passes(picked)
        last = rung
        watch.checkpoint(f"RUNG_{rung.upper()}", arm=mode, tied=rungs[rung], results=picked)
        if rungs[rung] < 3:
            break
        passing = rung

    control_rung = passing or last
    selected_cases = ["EN_c", NULL, "fi0"]
    if watch.elapsed() + 2 * (plan["panel"]["seconds"] + WRAP) > watch.HARD - watch.CLOSEOUT:
        selected_cases.remove("fi0")
        remaining_drops.append("shuffled fi0")
    control = execute(plan, [f"shuffled_{mode}_{control_rung}_{tag}" for tag in selected_cases])
    results.update(control)
    clean = len(control) == 3 and all(row.get("null_clean") for row in control.values())
    watch.checkpoint("STAGE3", status="PASS", winner=mode.upper(), off_quarter=off_score, rungs=rungs,
                     passing_rung=passing, control_rung=control_rung, controls_clean=clean,
                     dropped=remaining_drops, results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("pilot", "panel"))
    args = parser.parse_args()
    setup()
    globals()[args.stage]()
