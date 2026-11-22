"""Measure eager W4 formula size and run the frozen open practice ladder."""
import math
from pathlib import Path
import sys

from fm1577_common import GIB, LENGTHS, awake, read, replay, seen_entries, write
from gp1581_runtime import pin
from ws1584_plants import LANGUAGES, SIZES, paths
from ws1584_runtime import HARD_LIMIT, OUT, ROOT, RSS_LIMIT, WORK, checkpoint, resources, run_child, setup

WORKER = ROOT / "scripts/ws1584_worker.py"
EAGER = ROOT / "scripts/fm1577_worker.py"
RUNS = WORK / "runs"
CLOSEOUT = 600
NULL_CAP = 300
SEARCH_LADDER = ((33, "EN", 900), (37, "EN", 2700), (37, "FI", 2700), (43, "EN", 3600))


def tally_tag(n, lang):
    return f"W4-{n}-{lang}"


def stage_begin(number, start, soft_limit):
    now = awake()
    deadline = min(now + soft_limit, start + HARD_LIMIT - CLOSEOUT)
    checkpoint(f"STAGE{number}_START", start, status="RUNNING", deadline_awake=deadline,
               resources=resources())
    if now >= deadline:
        raise TimeoutError(f"Stage {number} has no awake budget")
    return deadline


def measured_run(tag, args, output, cap, deadline):
    receipt = OUT / f"RUN_{tag}.json"
    if receipt.exists():
        result = read(receipt)
        if result["output"]:
            assert pin(output) == result["output"]
        return result
    result = run_child(args, output, cap, deadline)
    result["input"] = pin(Path(args[2]))
    result["output"] = result.get("output")
    write(receipt, result)
    print(tag, result["status"], round(result.get("cpu_seconds", 0), 2), "CPU s", flush=True)
    return result


def probe(tag, packet, mode, deadline, cap, key=None):
    run_tag = f"{tag}-{mode}"
    output = RUNS / f"{run_tag}.json"
    timing = measured_run(run_tag, [WORKER, mode, packet, output, "{start}", key or "-"],
                          output, cap, deadline)
    raw = read(output) if output.exists() else {}
    return timing, raw


def power_fit(pairs):
    if len({x for x, _ in pairs}) < 2:
        return None
    xs, ys = zip(*[(math.log(x), math.log(y)) for x, y in pairs], strict=True)
    xm, ym = sum(xs) / len(xs), sum(ys) / len(ys)
    variance = sum((x - xm) ** 2 for x in xs)
    slope = sum((x - xm) * (y - ym) for x, y in zip(xs, ys, strict=True)) / variance
    residual = sum((y - ym - slope * (x - xm)) ** 2 for x, y in zip(xs, ys, strict=True))
    total = sum((y - ym) ** 2 for y in ys)
    return dict(exponent=slope, coefficient=math.exp(ym - slope * xm),
                log_r_squared=(1 - residual / total) if total else None, observations=len(xs))


def stage2(start):
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    deadline = stage_begin(2, start, 1200)
    rows, rates = {}, []
    adapter_verified = False
    for n in SIZES:
        for lang in LANGUAGES:
            tag = tally_tag(n, lang)
            packet, key, _ = paths(n, lang)
            timing, count = probe(tag, packet, "count", deadline, 240)
            row = rows[tag] = dict(cards=n, language=lang, count_run=timing)
            if timing["status"] != "COUNTED":
                continue
            row["cnf"] = count["initial_cnf"]
            row["families"] = count["families"]
            row["topology"] = count["topology"]
            if n == 29 and lang == "EN":
                assert row["cnf"] == read(OUT / "STAGE0.json")["worker_replay"]["initial_cnf"]
                control, wide = probe(tag, packet, "count-wide", deadline, 240)
                adapter_verified = control["status"] == "COUNTED" and all(
                    count[field] == wide[field] for field in ("initial_cnf", "families", "topology"))
                assert adapter_verified
            clauses = row["cnf"]["clauses"]
            estimate = int((1.20 * max(rates) if rates else 180) * clauses + (128 << 20))
            row["estimated_load_peak_bytes"] = estimate
            if estimate >= RSS_LIMIT:
                row["load_status"] = "PREDICTED_ABOVE_6_GIB"
            else:
                run, loaded = probe(tag, packet, "keyed", deadline, 300, key)
                row["keyed_run"] = run
                row["load_status"] = run["status"]
                if "load_rss_bytes" in loaded:
                    row["load_rss_bytes"] = loaded["load_rss_bytes"]
                    row["load_seconds"] = loaded["load_seconds"]
                    row["load_native_clauses"] = loaded["native_clauses_at_load"]
                    assert row["cnf"] == loaded["initial_cnf"]
                    rates.append(max(row["load_rss_bytes"], 0) / clauses)
                if run["status"] == "SAT":
                    row.update(replay_messages=loaded["replay_messages"],
                               assumptions=loaded["assumptions"],
                               assumption_sat_seconds=loaded["assumption_sat_seconds"])
            write(WORK / "stage2-progress.json", rows)

    counts = [(row["cards"], row["cnf"]["clauses"]) for row in rows.values() if "cnf" in row]
    loads = [(row["cards"], row["load_rss_bytes"]) for row in rows.values()
             if row.get("load_status") == "SAT"]
    checkpoint("STAGE2", start, status="COMPLETE" if len(counts) == 12 else "INCOMPLETE",
               rows=rows, wide_adapter_verified=adapter_verified, clauses_fit=power_fit(counts),
               load_rss_fit=power_fit(loads), largest_keyed_cards=max((n for n, _ in loads), default=None))


def eager_search(tag, packet, cap, deadline):
    output = RUNS / f"{tag}-search.json"
    run = measured_run(f"{tag}-search", [EAGER, "W4", packet, output, "{start}", "{cap}", "-", "-"],
                       output, cap, deadline)
    return run, read(output) if output.exists() else {}


def grade(packet, planted, recovered):
    assert replay(packet, recovered, "W4") == 9
    assert planted["plaintext"] == recovered["plaintext"]
    used = seen_entries(planted, packet["sites"])
    match = sum(planted["T"][x][slot] == recovered["T"][x][slot] for x, slot in used)
    names = sum(left == right for left, right in zip(planted["q"], recovered["q"], strict=True))
    return dict(messages=9, letters=sum(LENGTHS), observed_entries=len(used),
                agreed_entries=match, reset_slots_equal=names, passed=match == len(used))


def stage3(start):
    sizes = read(OUT / "STAGE2.json")["rows"]
    deadline = stage_begin(3, start, HARD_LIMIT)
    results = {}
    stop = None
    for n, lang, cap in SEARCH_LADDER:
        tag = tally_tag(n, lang)
        row = results[tag] = dict(cards=n, language=lang, budget_seconds=cap)
        load = sizes[tag].get("load_status")
        prior_en = results.get("W4-37-EN", {}).get("plant", {})
        if stop:
            row.update(status="SKIPPED", reason=stop)
            continue
        if n == 43 and (prior_en.get("status") != "SAT" or prior_en["first_certificate_seconds"] > 1800):
            row.update(status="SKIPPED", reason="37 EN did not certify within 1,800 s")
            continue
        if load != "SAT":
            memory = load in {"PREDICTED_ABOVE_6_GIB", "MEMORY_CAP"}
            row.update(status="MEMORY_LIMIT" if memory else "SKIPPED", reason=f"Keyed preflight: {load}")
            stop = f"{tag}: {row['reason']}"
            continue
        if awake() + cap + NULL_CAP > deadline:
            row.update(status="SKIPPED", reason="Full search and shuffle do not fit remaining awake time")
            stop = f"{tag}: awake budget"
            continue
        packet, key, shuffle = paths(n, lang)
        run, raw = eager_search(tag, packet, cap, deadline)
        row.update(status=run["status"], plant=run)
        if run["status"] == "SAT":
            row["grade"] = grade(read(packet), read(key), raw["certificate"])
            shuffle_run, shuffle_raw = eager_search(f"{tag}-shuffle", shuffle, NULL_CAP, deadline)
            row["shuffle"] = shuffle_run
            if shuffle_run["status"] == "SAT":
                assert replay(read(shuffle), shuffle_raw["certificate"], "W4") == 9
                row["status"] = "SOUNDNESS_ALARM"
            elif not row["grade"]["passed"]:
                row["status"] = "ENTRY_MISMATCH"
        if row["status"] != "SAT":
            stop = f"{tag}: {row['status']}"
        write(WORK / "stage3-progress.json", results)
    en, fi = (results[f"W4-37-{lang}"] for lang in LANGUAGES)
    old = {"EN": (56.40, 46.22, 21.7), "FI": (124.37, 103.10, 34.2)}
    growth = {}
    for row in (en, fi):
        run = row.get("plant", {})
        t, cpu, ratio = old[row["language"]]
        if row["status"] == "SAT":
            growth[row["language"]] = dict(kind="CERTIFICATE", elapsed_ratio=run["first_certificate_seconds"] / t,
                                           cpu_ratio=run["cpu_seconds"] / cpu, l1249_elapsed_ratio=ratio)
        elif row["status"] == "TIME_CAP":
            growth[row["language"]] = dict(kind="LOWER_BOUND", elapsed_ratio=run["elapsed_awake_seconds"] / t,
                                           cpu_ratio=run["cpu_seconds"] / cpu, l1249_elapsed_ratio=ratio)
    english_climb = {results[tag]["status"] for tag in ("W4-33-EN", "W4-37-EN")}
    statuses = {row["status"] for row in results.values()}
    if statuses & {"SOUNDNESS_ALARM", "ENTRY_MISMATCH"}:
        verdict = "SOUNDNESS_ALARM"
    elif en["status"] == fi["status"] == "SAT" and all(
            val["elapsed_ratio"] <= val["l1249_elapsed_ratio"] for val in growth.values()):
        verdict = "W4-SCALES"
    elif en["status"] == "SAT":
        verdict = "W4-EN37"
    elif english_climb & {"MEMORY_CAP", "MEMORY_LIMIT"}:
        verdict = "W4-MEMWALL"
    elif "TIME_CAP" in english_climb:
        verdict = "W4-STEEP"
    else:
        verdict = "INCOMPLETE"
    checkpoint("STAGE3", start, status=verdict, results=results, growth_vs_29=growth,
               stop_reason=stop, load_noises="CPU and awake seconds both retained")


def main():
    setup()
    start = read(OUT / "START.json")["start_awake"]
    command, = sys.argv[1:]
    if command == "size":
        stage2(start)
    elif command == "search":
        stage3(start)
    else:
        raise ValueError(command)


if __name__ == "__main__":
    main()
