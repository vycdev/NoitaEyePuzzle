"""Own the clock, process limits and stage receipts for the row-repair practice runs."""

import json
from collections import Counter
from hashlib import sha256
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys

from ft1578_runtime import (Child, GIB, ROOT, awake, environment, free_disk, pin,
                            read, throw_interrupt, utc, verify, write)

WORK = ROOT / "generated/rowrepair57_1702"
OUT = ROOT / "results/rowrepair57_1702_20261123"
environment(WORK / "rr1702_tmp")
START = read(OUT / "START.json")
HARD_END = START["start_awake"] + START["hard_awake_seconds"]
CLOSEOUT = 120

from rr1702_inputs import BOOK, CASES, FRESH, GEOMETRY, PILOTS, SEEDS, known_key, options, workfile
from rr1702_solver import BRANCH_CAPS, DIVERGENCES, WINDOW, schedule, stock, used_rows


def clock():
    return round(awake() - START["start_awake"], 3)


def stamp(name, **fields):
    document = dict(utc=utc(), awake_seconds=clock(), remaining_seconds=round(HARD_END - awake(), 3),
                    **fields)
    write(OUT / f"{name}.json", document)
    print(name, document.get("status"), document["awake_seconds"], flush=True)
    return document


def begin(stage, cap=None):
    start = awake()
    end = HARD_END - CLOSEOUT
    if cap is not None:
        end = min(end, start + cap)
    if stage == 0:
        end = min(end, START["start_awake"] + START["stage0_budget_seconds"])
    stamp(f"STAGE{stage}_START", status="RUNNING", stage_deadline_awake=end, free_bytes=free_disk())
    if end <= start:
        raise TimeoutError(f"Insufficient awake time to start stage {stage}")
    return end


def child(label, entry, args, end, cap, *, allow_stop=False):
    seconds = min(cap, end - awake())
    if seconds <= 0:
        raise TimeoutError(f"No awake time left for {label}")
    timing = Child(entry, args, workfile(label, "log"), seconds).wait()
    timing["label"] = label
    timing["entry"] = entry
    timing["log"] = pin(workfile(label, "log"))
    write(workfile(label, "timing.json"), timing)
    print(label, round(timing["awake_seconds"], 2), timing["watchdog"], flush=True)
    if timing["peak_sampled_threads"] > 1:
        raise RuntimeError(f"{label} exceeded its worker resource limit")
    limit = timing["watchdog"] in ("time", "memory")
    if (timing["returncode"] or limit) and not (allow_stop and limit):
        tail = workfile(label, "log").read_text()[-5000:]
        raise RuntimeError(f"{label} exited with {timing['returncode']}: {tail}")
    return timing


def prep(label, action, args, end, cap=180):
    if workfile(label, "log").exists():
        label = f"{label}-retry"
    return child(label, "rr1702_inputs.py", (action, *args), end, cap)


def stage0():
    end = begin(0)
    prepared = workfile("stage", "json")
    roundtrips = workfile("roundtrips", "json")
    audit = workfile("tiny", "json")
    timings = []
    try:
        if not prepared.exists():
            timings.append(prep("stage-inputs", "stage", (prepared,), end))
        for label in CASES:
            if not options(label)[3].exists():
                timings.append(prep(f"first-{label}", "first", (label,), end, 300))
        orders = {label: read(options(label)[3]) for label in CASES}
        assert [orders[label]["hits"] for label in CASES[:3]] == [985, 488, 243]
        assert [orders[label]["supplied"] for label in CASES] == [1027, 1027, 899, 1027]
        timings.append(prep("roundtrips", "roundtrip", (roundtrips,), end))
        timings.append(child("tiny", "rr1702_checks.py", (audit,), end, 360))
        assert read(audit)["status"] == "PASS"
    except (AssertionError, RuntimeError, TimeoutError, OSError) as err:
        stamp("STAGE0", status="FAIL", error=str(err), timings=timings)
        raise
    first_timings = [read(p) for p in sorted(WORK.glob("rr1702_first-*.timing.json"))]
    stamp("STAGE0", status="PASS", timings=timings, first_choice_timings=first_timings,
          roundtrips=read(roundtrips),
          tiny=read(audit), first_choice=orders, **read(prepared))


def freeze():
    deadline = begin(1)
    preflight = read(OUT / "STAGE0.json")
    assert preflight["status"] == "PASS"
    orders = {}
    inputs = {}
    for label in CASES:
        packet, root, first, order = options(label)
        inputs[label] = list(map(pin, (packet, root, first, order)))
        ranking = read(order)
        branches = list(schedule(ranking))
        orders[label] = dict(ranking, branch_counts=dict(Counter(map(len, branches))),
                             schedule_sha256=sha256(json.dumps(branches).encode()).hexdigest())
    stamp(
        "FREEZE", status="FROZEN", stage0=pin(OUT / "STAGE0.json"), inputs=inputs, orders=orders,
        code=[pin(p) for p in sorted((ROOT / "scripts").glob("rr1702_*.py"))],
        incoming_83=[pin(x) for x in options("83-fi-full")[:2]],
        archived_formula=preflight["formula_sources"],
        order_rule=dict(window=WINDOW, mismatches=DIVERGENCES,
                        traversal="Message order, then positions from each reset. Count every mismatch.",
                        score="Move applications within the preceding window, excluding the current read.",
                        ties="Number of archived failing assumption cores naming the row, then row id.",
                        eligible="Variable rows used before another supplied emission in the same message.",
                        missing_cores="Zero counts where 1694 did not run a ranked arm."),
        search=dict(freed_sizes=[1, 2, 3], seconds_per_branch=BRANCH_CAPS,
                    pairs="All pairs by summed score, equal totals in individual row order.",
                    triples="All triples among the first eight rows, in the same order as pairs.",
                    passes=["Fixed companions at first choice", "Companions limited to their top two"],
                    fixed_prefix_pruning="Shared reset and deterministic segments impose necessary"
                    " glyph bijections and constraints on adjacent free move arcs.",
                    names="No hard restriction from the starting names. Names are inferred or solved.",
                    free_menu="Unrestricted legal L1249 before sound observation constraints.",
                    acceptance="Legal key and independent pull-encrypt and push-decrypt of every full"
                    " message, including all hidden suffix cells and all supplied letters."),
        resources=dict(child_limit_bytes=5 * GIB, workers=1, worker_threads=1, pilot_awake=1800,
                       pilot_case_seconds=600, main_case_seconds=3600, optional_83_seconds=2400,
                       closeout_seconds=CLOSEOUT, hard_seconds=10800),
        pilot=dict(book=pin(BOOK), geometry=pin(GEOMETRY), seeds=SEEDS, cases=PILOTS,
                   provenance=[pin(ROOT / "scripts" / f) for f in
                               ("eg1279_common.py", "eg1279_priors.py", "eg1279_generator.py", "tq1283_common.py")],
                   corruption="Uniform sampling without replacement from used variable rows. Draw"
                   " legal donor rows independently, skipping donors that make no ciphertext change"
                   " when substituted alone. Keep the true initial names as phases only.",
                   second_choices="Retain the first distinct frozen smoother choice behind each corrupted start row.",
                   gate="At least three of four independently certified within their caps, plus the"
                   " 43-card English smoother first-choice regression."),
        main=dict(order=["57-fi-full", "57-fi-null", "57-en-full"],
                  paired_cap="Both Finnish arms get 3,600 seconds if the overall clock permits. If"
                  " necessary, shorten their equal caps to preserve time for English and closeout.",
                  success="At least one 57-card plant certificate and zero shuffle certificates.",
                  optional_83="Only after both 57-card certificates and zero shuffle certificates,"
                  " with 2,400 seconds available before closeout."),
        freeze_checkout_ref=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        command="/Users/vycdev/eyeloop/venv/bin/python -B scripts/rr1702_run.py",
    )
    assert awake() < deadline


def require_published(path):
    relative = str(path.relative_to(ROOT))
    digest = subprocess.check_output(["git", "hash-object", relative]).strip()
    published = subprocess.check_output(["git", "rev-parse", f"origin/main:{relative}"]).strip()
    if published != digest:
        raise RuntimeError(f"{relative} has not been published on origin/main")


def load_freeze():
    path = OUT / "FREEZE.json"
    require_published(path)
    frozen = read(path)
    for spec in [*frozen["code"], *frozen["archived_formula"].values(), frozen["stage0"],
                 *frozen["incoming_83"], *(p for group in frozen["inputs"].values() for p in group)]:
        verify(spec)
    return frozen


def search_case(label, inputs, end, cap):
    result = workfile(label, "result.json")
    journal = workfile(label, "branches.jsonl")
    args = lambda start: (*inputs, result, journal, min(end, start + cap) - 0.35, os.getpid())
    timing = child(f"solve-{label}", "rr1702_solver.py", args, end, cap, allow_stop=True)
    outcome = read(result)
    if timing["watchdog"] == "memory":
        status = "MEMORY_CAP"
    elif outcome is None:
        assert timing["watchdog"] == "time"
        status = "TIME_CAP"
    else:
        status = outcome["status"]
    counts, last = Counter(), None
    if journal.exists():
        for line in journal.read_text().splitlines(keepends=True):
            if not line.endswith("\n"):
                break
            last = json.loads(line)
            counts[f"{last['pass_number']}:{last['status']}"] += 1
    final = {k: v for k, v in (outcome or {}).items() if k != "certificate"}
    final.update(status=status, label=label, timing=timing, counts=dict(counts), last_branch=last,
                 journal=pin(journal) if journal.exists() else None,
                 result=pin(result) if result.exists() else None)
    if status == "CERTIFIED":
        assert outcome.get("certificate") and outcome["independent"]["messages"] == 9
    return final


def stage2():
    load_freeze()
    end = begin(2, 1800)
    preparations = [prep("pilot-plant", "plant", (), end), prep("pilot-first", "first", (FRESH,), end, 300),
                    prep("pilot-inputs", "pilot", (), end)]
    pilot = read(workfile("pilot", "assets.json"))
    stamp("PILOT_INPUTS", status="SEALED", provenance=read(workfile(FRESH, "provenance.json")),
          starts=pilot, orders={x["label"]: read(ROOT / x["order"]["path"]) for x in pilot},
          timings=preparations)
    regression = search_case("43-en-regression", options("43-en-full"), end, 600)
    searches = []
    for row in pilot:
        label = row["label"]
        if awake() + 1 >= end:
            searches.append(dict(label=label, status="STAGE_DEADLINE"))
        else:
            paths = [ROOT / verify(row[field])["path"] for field in ("packet", "root", "start", "order")]
            searches.append(search_case(label, paths, end, 600))
        stamp("PILOT_PROGRESS", status="RUNNING", regression=regression, searches=searches)
    passed = sum(r["status"] == "CERTIFIED" for r in searches)
    gate = passed >= 3 and regression["status"] == "CERTIFIED"
    stamp("STAGE2", status="PASS" if gate else "FAIL", regression=regression,
          searches=searches, pilot_certified=passed, pilot_count=len(pilot),
          fixed_input_receipt=pin(OUT / "PILOT_INPUTS.json"))


def stage3():
    load_freeze()
    if read(OUT / "STAGE2.json")["status"] != "PASS":
        stamp("STAGE3", status="GATED_OFF", reason="Pilot requirement failed")
        return
    end = begin(3)
    pair_budget = min(3600, int((end - awake() - 300) / 2))
    if pair_budget <= 0:
        stamp("STAGE3", status="HARD_TIME_LIMIT", reason="Insufficient time for the matched pair")
        return
    trials = []
    for label in ("57-fi-full", "57-fi-null", "57-en-full"):
        cap = 3600 if label == "57-en-full" else pair_budget
        trials.append(search_case(label, options(label), end, cap))
        stamp("MAIN_PROGRESS", status="RUNNING", searches=trials)
    fi, null, en = trials
    silent = null["status"] != "CERTIFIED"
    num = sum(r["status"] == "CERTIFIED" for r in (fi, en))
    status = "PASS" if num and silent else ("SHUFFLE_KEY" if not silent else "NO_PLANT_CERTIFICATE")
    stamp("STAGE3", status=status, searches=trials, plant_certificates=num,
          shuffle_silent=silent, matched_cap=pair_budget, decisions_sealed=True)


def stage4():
    load_freeze()
    main = read(OUT / "STAGE3.json")
    remaining = HARD_END - CLOSEOUT - awake()
    if main.get("plant_certificates") != 2 or not main.get("shuffle_silent") or remaining < 2400:
        stamp("STAGE4", status="GATED_OFF", remaining_before_closeout=remaining,
              reason="Requires two 57-card certificates, a silent shuffle, and 2,400 seconds")
        return
    end = begin(4, 2400)
    prep_timing = prep("first-83-fi-full", "first", ("83-fi-full",), end, 300)
    result = search_case("83-fi-full", options("83-fi-full"), end, 2400)
    stamp("STAGE4", status=result["status"], result=result, preparation=prep_timing,
          order=read(options("83-fi-full")[3]), decisions_sealed=True)


def differences(case, truth, key):
    names = sum(x != y for x, y in zip(truth["q"], key["q"], strict=True))
    wrong = [x for x in range(case.a) if truth["T"][x] != key["T"][x]]
    used = set(used_rows(case))
    return dict(names_wrong=names, names_total=case.n, rows_wrong=wrong,
                used_rows_wrong=[x for x in wrong if x in used], variable_rows_used=len(used))


def postgrade():
    assert read(OUT / "STAGE2.json")["status"] in ("PASS", "FAIL")
    assert (OUT / "STAGE3.json").exists() and (OUT / "STAGE4.json").exists()
    full = {}
    for label in ("43-en-full", "57-fi-full", "57-en-full", "83-fi-full"):
        packet, _, first, order = options(label)
        if not first.exists():
            continue
        truth = known_key(label)
        case = stock.load_case(packet)
        observed = read(order)["order"]
        result = read(workfile("43-en-regression" if label == "43-en-full" else label, "result.json"))
        winner = result.get("certificate") if result else None
        full[label] = dict(first_choice=differences(case, truth, read(first)["guess"]),
                           certificate=differences(case, truth, winner) if winner else None,
                           ranks={str(x): observed.index(x) + 1 if x in observed else None for x in (3, 20)})
    pilot = {}
    for label, k, _ in PILOTS:
        tag = f"{label}-k{k}"
        path = workfile(tag, "evaluator.json")
        if not path.exists():
            continue
        rows = read(path)["changed_rows"]
        observed = read(workfile(tag, "order.json"))["order"]
        result = read(workfile(tag, "result.json"))
        winner = result.get("certificate") if result else None
        truth = read(workfile(FRESH, "evaluator.json")) if label == FRESH else known_key(label)
        case = stock.load_case(options(label)[0])
        pilot[tag] = dict(corrupted_rows=rows, ranks={str(x): observed.index(x) + 1 for x in rows},
                          certificate=differences(case, truth, winner) if winner else None)
    shuffle_order = read(options("57-fi-null")[3])["order"]
    stamp("GRADE", status="GRADED_AFTER_DECISIONS", full=full, pilot=pilot,
          shuffle_ranks={str(x): shuffle_order.index(x) + 1 if x in shuffle_order else None for x in (3, 20)})


def resources():
    paths = sorted(WORK.glob("rr1702_*.timing.json"))
    rows = [read(path) for path in paths]
    stamp("RESOURCES", status="REAPED", children=len(rows),
          children_reaped=sum(row["reaped"] for row in rows),
          cpu_seconds=sum(row["cpu_seconds"] for row in rows),
          time_caps=sum(row["watchdog"] == "time" for row in rows),
          memory_caps=sum(row["watchdog"] == "memory" for row in rows),
          peak_child_gib=max((row["peak_rss_bytes"] for row in rows), default=0) / GIB,
          max_sampled_threads=max((row["peak_sampled_threads"] for row in rows), default=0),
          owned_children=rows)
    discard = [p for p in sorted(WORK.glob("rr1702_*"))
               if p.is_file() and (p.suffix == ".log" or p.name.endswith(
                   (".branches.jsonl", ".timing.json", ".json.tmp")))]
    receipts = [pin(path) for path in discard]
    for path in discard:
        path.unlink()
    tmp = WORK / "rr1702_tmp"
    if tmp.exists():
        shutil.rmtree(tmp)
    files = [pin(path) for path in sorted(WORK.glob("rr1702_*")) if path.is_file()]
    stamp("RETENTION", status="RECORDED", total_bytes=sum(p["bytes"] for p in files), files=files,
          kept="Compact rerun packets, roots, ranker, soft tables, sealed starts, orders and witnesses.",
          removed="Owned logs, branch journals, timing copies and temporary/cache files.",
          removed_files=receipts,
          regeneration=["scripts/rr1702_run.py stage0", "scripts/rr1702_run.py stage2",
                        "scripts/rr1702_run.py stage3", "scripts/rr1702_run.py stage4"])


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, throw_interrupt)
    actions = {"stage0": stage0, "freeze": freeze, "stage2": stage2, "stage3": stage3,
               "stage4": stage4, "grade": postgrade, "resources": resources}
    actions[sys.argv[1]]()
