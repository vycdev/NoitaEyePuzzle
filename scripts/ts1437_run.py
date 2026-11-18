"""Freeze, pilot, seal and grade the step 1437 synthetic practice runs."""
from importlib.metadata import version
from pathlib import Path
import subprocess
import sys

from cn1420_stages import validate_witness
from lr1434_score import Model, RULES, select
from sc1409_replay_io import parse, pin, read, text_hash, write
from ts1437_checks import alternatives
from ts1437_pins import (CANONICAL_OUT, CHECK, NEED, OUT, REPLAY, WORK, configure, old, previous,
                         stage0, supervisor, truth_key)
from ts1437_search import (FILLINGS, LIBRARY, MESSAGES, PILOT_SECONDS, POOL_SECONDS,
                           REPAIR_SECONDS, SEED, SPAN_SECONDS, WIDTHS, hidden_start)

TAGS = ("EN_a", "EN_c", "cr_en1", "cr_fi0")
PILOTS = ("EN_a", "cr_fi0")
COMPILER = ["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-dynamiclib",
            "scripts/ts1437_tail.cpp", "-o", LIBRARY]
SOURCES = [Path("scripts") / f"ts1437_{file}" for file in
           ("tail.cpp", "search.py", "pins.py", "checks.py", "run.py")]
DEPENDENCIES = [Path("scripts") / name for name in
                ("mb1405_moves.h", "mv1401_matching.h", "lr1434_score.py",
                 "lr1434_run.py", "lr1434_toys.py")]
THRESHOLD = 1007


def timed(tag, script, args, cap):
    # The native span and case deadlines leave time to verify and seal.
    deadline = supervisor.awake() + cap - 2.0
    return tag, [supervisor.PYTHON, "-B", f"scripts/ts1437_{script}.py", *args, str(deadline)], cap


def scoping(tag, freeze=None):
    spec = (freeze or old("FREEZE"))["cases"][tag]
    return [CHECK(spec[field]) for field in ("solver_input", "root", "first_incumbent")]


def checks():
    supervisor.begin(1)
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    compiled = supervisor.child("build", COMPILER, 60)
    prior = previous.checked_prior()
    examples = read(CHECK(prior["stage1"]))["toys"]
    toy_inputs = [CHECK(examples[name]["input"]) for name in ("full", "short")]
    toy_timing = supervisor.child(*timed("toys", "checks", ["toy", *toy_inputs], 90))
    toy = read(WORK / "outputs/toys.json")
    assert toy["status"] == "PASS" and toy["checks"] >= 20
    supervisor.checkpoint("TOYS", status="PASS", results=toy, timing=toy_timing, build=compiled,
                          compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
                          library=pin(LIBRARY))
    jobs = [timed(f"existence_{tag}", "checks", ["existence", tag, *scoping(tag)],
                  SPAN_SECONDS+5) for tag in PILOTS]
    timings = supervisor.children(jobs)
    result = {}
    membership_jobs = []
    for tag in PILOTS:
        name = f"existence_{tag}"
        timing = timings[name]
        assert timing["returncode"] == 0 and timing["watchdog"] is None and timing["reaped"]
        packet, _, seed = scoping(tag)
        case = parse(packet)
        truth = truth_key(case, prior["cases"][tag])["plaintext"]
        baseline = read(seed)["witness"]["plaintext"]
        stats = read(WORK / "outputs" / f"{name}.json")
        message, start = stats["message"] - 1, stats["start_index"]
        assert all(line == truth[m] for m, line in enumerate(baseline) if m != message)
        assert baseline[message][:start] == truth[message][:start]
        seen = alternatives(CHECK(stats["log"]))
        assert len(seen) == stats["fillings"]
        found = tuple(truth[message][start:]) in seen
        assert found or stats["stop"] != "EXHAUSTED", "exhaustive search missed a known legal filling"
        result[tag] = stats | dict(timing=timing, planted_exterior=True, planted_enumerated=found)
        if not found:
            query = WORK / "inputs" / f"membership_{tag}.json"
            write(query, dict(suffix=truth[message][start:]))
            membership_jobs.append(timed(f"membership_{tag}", "checks",
                                         ["membership", tag, *scoping(tag), query],
                                         SPAN_SECONDS+5))
    if membership_jobs:
        for name, timing in supervisor.children(membership_jobs).items():
            tag = name.removeprefix("membership_")
            assert timing["returncode"] == 0 and timing["watchdog"] is None and timing["reaped"]
            stats = read(WORK / "outputs" / f"{name}.json")
            status = stats["stop"]
            observed = alternatives(CHECK(stats["log"]))
            expected = tuple(read(WORK / "inputs" / f"{name}.json")["suffix"])
            assert observed == ([expected] if stats["fillings"] else [])
            assert observed or status == "TIME"
            result[tag]["membership_query"] = stats | dict(timing=timing,
                                                           planted_enumerated=bool(observed),
                                                           suffix_supplied=True, key_supplied=False)
    supervisor.checkpoint("STAGE1", status="PASS", existence=result, toy=pin(OUT / "TOYS.json"))


def freeze():
    assert not REPLAY
    supervisor.begin("1_FREEZE")
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    past = old("FREEZE")
    assert all(path.is_file() for path in SOURCES + DEPENDENCIES)
    supervisor.checkpoint(
        "FREEZE", status="FROZEN_REUSED_SYNTHETIC_PRACTICE", step=1437, synthetic_only=True,
        framing="3/8 prefixes (385 of 1027 letters), 29-card L1249, readers supplied, names unknown",
        upstream=pin(previous.OUT / "FREEZE.json"), cases=past["cases"],
        null=past["null"] | {"pool": read(OUT / "STAGE0.json")["null"]["pool"]},
        scoring=past["scoring"], stage0=pin(OUT / "STAGE0.json"), stage1=pin(OUT / "STAGE1.json"),
        source=[pin(path) for path in SOURCES + DEPENDENCIES],
        build={"command": list(map(str, COMPILER)), "library": pin(LIBRARY),
               "versions": dict(python=sys.version.split()[0], numpy=version("numpy"),
                                pysat=version("python-sat"))},
        budget=dict(awake_seconds=12600, min_disk_bytes=6*supervisor.GIB,
                    max_rss_bytes=4*supervisor.GIB, max_concurrent_children=2,
                    saved_pool_seconds=POOL_SECONDS, extra_seconds=REPAIR_SECONDS,
                    total_panel_seconds=POOL_SECONDS+REPAIR_SECONDS,
                    pilot_seconds=PILOT_SECONDS, span_seconds=SPAN_SECONDS,
                    distinct_fillings=FILLINGS),
        solver=dict(
            fixed="Pin all letters outside one hidden suffix. A ciphertext-prefix edge also fixed in another message remains fixed.",
            propagation="Share one bijection for each ciphertext-prefix deck and each letter action. Apply supplied reader observations in both directions, prune legal row support, and propagate glyph positions through all active before/action/after compositions. Restrict reset names by all-different matching. Start only from pinned prefix key domains.",
            search="DFS chooses letters chronologically with descending conditional R2 (then ascending letter). When propagation and replay require a remaining perturbation, split on a smallest unresolved shared arc on a failed read path, trying the incumbent or a legal completion first. Prove existence once per distinct text and independently replay all nine messages.",
            accept="Strictly higher frozen full hidden-letter R2 mean. Keep the best legal filling found before either span cap.",
            target=f"Per pass, take the {MESSAGES} messages with lowest mean hidden-letter R2 terms, breaking ties by message index. For each, try suffixes of widths {WIDTHS} and the whole hidden suffix, clamped and deduplicated in order.",
            random=f"Same widths and caps. Select up to {MESSAGES} distinct messages in uniformly sampled order per pass with Random({SEED}), reset per case.",
            stop="Case cap or first complete pass with zero strict improvements.",
            diagnostics="Only the separate existence control targets message 8. Its fallback membership query supplies the proposed suffix but leaves every key component free. Pilot and panel never receive that query."),
        admission=dict(
            pilot="Run TAIL for 300 awake seconds each on EN_a and fi0. Release panel only if either pilot exhaustively finishes any whole hidden tail within 120 awake seconds.",
            panel="Four TAIL cases including confirmation, two paired RANDOM cases, and saved zero-certificate 1400 null.",
            C1="Replace the original stable R2 leader at its encounter index, then rerank via frozen R2 else guarded R0. Preserve the remainder of the pool.",
            cutoff=THRESHOLD, total=1027, equivalence="Both legal keys re-encrypt the complete nine-message packet exactly.",
            handoff="At least three passing C1 returns and a clean abstaining null. Reused practice earns zero fresh gate credit."))


def published():
    path = CANONICAL_OUT / "FREEZE.json"
    protocol = read(path)
    NEED(path.read_bytes() == previous.git_blob("origin/main", path), "freeze must be on origin/main")
    for field in ("upstream", "stage0", "stage1"):
        CHECK(protocol[field])
    for item in protocol["source"] + protocol["scoring"]["assets"]:
        CHECK(item)
    for field in ("r2", "guard"):
        CHECK(protocol["scoring"][field])
    # Building the identical source can change Mach-O UUIDs. Rebuild is a
    # regeneration step, while this exact local frozen run is binary-pinned.
    CHECK(read(OUT / "TOYS.json")["library"] if REPLAY else protocol["build"]["library"])
    for tag in TAGS:
        scoping(tag, protocol)
        CHECK(protocol["cases"][tag]["pool"])
    for field in ("solver_input", "root", "pool"):
        CHECK(protocol["null"][field])
    return protocol


def run_batch(protocol, specs, cap):
    jobs = [timed(run, "search", [*scoping(tag, protocol), mode, run], cap)
            for run, tag, mode in specs]
    rows = {}
    for run, timing in supervisor.children(jobs).items():
        output = WORK / "outputs" / f"{run}.json"
        assert timing["reaped"]
        assert timing["returncode"] == 0 and timing["watchdog"] is None, (run, timing)
        data = read(output)
        assert data["status"] in ("CASE_TIME", "NO_IMPROVEMENT") and data["active"] is None
        rows[run] = dict(timing=timing, output=pin(output), status=data["status"],
                         tried=len(data["spans"]),
                         finished=sum(s["stop"] == "EXHAUSTED" for s in data["spans"]),
                         whole_finished=[{k: span[k] for k in ("message", "size", "elapsed", "fillings")}
                                         for span in data["spans"] if span["whole"] and span["stop"] == "EXHAUSTED"])
    return rows


def pilot():
    supervisor.begin("1_PILOT")
    protocol = published()
    rows = run_batch(protocol, [(f"pilot_{tag}", tag, "TAIL") for tag in PILOTS], PILOT_SECONDS)
    passing = any(s["elapsed"] <= SPAN_SECONDS for row in rows.values() for s in row["whole_finished"])
    supervisor.checkpoint("PILOT", status="PASS" if passing else "STOP_PANEL", runs=rows,
                          freeze=pin(CANONICAL_OUT / "FREEZE.json"))
    return passing


def panel():
    supervisor.begin(2)
    assert read(OUT / "PILOT.json")["status"] == "PASS"
    protocol = published()
    specs = [(f"tail_{tag}", tag, "TAIL") for tag in ("EN_a", "cr_fi0", "EN_c", "cr_en1")]
    specs.extend((f"random_{tag}", tag, "RANDOM") for tag in PILOTS)
    runs = {}
    for start in range(0, len(specs), 2):
        runs.update(run_batch(protocol, specs[start:start+2], REPAIR_SECONDS))
        supervisor.checkpoint("PANEL_CHECKPOINT", status="RUNNING", runs=runs)
    return supervisor.checkpoint("STAGE2", status="SEALED", runs=runs, null=protocol["null"]["pool"])


def read_span_base(span, case):
    numbers = iter(map(int, CHECK(span["input"]).read_text().split()))
    for _ in range(5 + case.a + (case.a+1)*case.n):
        next(numbers)
    text = []
    for cipher in case.ciphertext:
        n = next(numbers)
        assert n == len(cipher)
        assert [next(numbers) for _ in range(n)] == cipher
        text.append([next(numbers) for _ in range(n)])
        for _ in range(n):
            next(numbers)
    return text


def scope_diagnosis(case, result, truth):
    compatible = []
    for span in result["spans"]:
        base = read_span_base(span, case)
        m, i = span["message"] - 1, span["start_index"]
        if any(a != b for k, (a, b) in enumerate(zip(base, truth, strict=True)) if k != m):
            continue
        if base[m][:i] != truth[m][:i]:
            continue
        tails = alternatives(CHECK(span["log"]))
        assert len(tails) == span["fillings"]
        found = tuple(truth[m][i:]) in tails
        assert found or span["stop"] != "EXHAUSTED"
        compatible.append(dict(number=span["number"], message=m+1, size=span["size"],
                               stop=span["stop"], planted_enumerated=found))
    return compatible


def grade_run(case_tag, saved, protocol, prior):
    case = parse(CHECK(protocol["cases"][case_tag]["solver_input"]))
    truth = truth_key(case, prior["cases"][case_tag])["plaintext"]
    records = read(CHECK(protocol["cases"][case_tag]["pool"]))["certificates"]
    stage0 = read(OUT / "STAGE0.json")["cases"][case_tag]
    index = stage0["leader"]
    result = read(CHECK(saved["output"]))
    assert records[index]["text_sha256"] == result["start_sha256"]
    final_hash = text_hash(result["witness"]["plaintext"])
    records[index] = dict(witness=result["witness"], text_sha256=final_hash)
    final = validate_witness(case, records[index], truth)
    model = Model(case)
    choices, scores = select(model, records, protocol["scoring"]["thresholds"])
    returns = {name: None if choices[name] is None else
               validate_witness(case, records[choices[name]], truth) | scores[choices[name]]
               for name in RULES}
    success = returns["C1"] is not None and returns["C1"]["correct"] >= THRESHOLD
    compatible = scope_diagnosis(case, result, truth)
    start_text = read(CHECK(protocol["cases"][case_tag]["first_incumbent"]))["witness"]["plaintext"]
    changed_messages = {m for m, (line, answer) in enumerate(zip(start_text, truth, strict=True), 1)
                        if line != answer}
    scheduled = {message for sweep in result["passes"] for message in sweep}
    failure = None
    if not success:
        if final["correct"] >= THRESHOLD:
            failure = "C1 abstention or reranking"
        elif any(s["planted_enumerated"] for s in compatible):
            failure = "R2 prefers wrong"
        elif any(s["stop"] == "TIME" for s in compatible):
            failure = "solve time"
        elif compatible:
            failure = "truth not enumerated before filling limit"
        elif changed_messages <= scheduled and result["status"] == "CASE_TIME":
            failure = "solve time before a compatible suffix"
        else:
            failure = "wrong message or suffix chosen"
    assert scores[index]["S"] == result["final_S"] >= result["start_S"] == stage0["start_R2"]
    spans = []
    for span in result["spans"]:
        keep = ("number", "sweep", "message", "start_index", "size", "whole", "stop",
                "elapsed", "root_seconds", "nodes", "key_nodes", "operations", "max_depth",
                "fillings", "unforced_names", "unforced_arcs", "row_counts", "accepted", "start_S", "best_S")
        spans.append({k: span[k] for k in keep})
    return dict(start_correct=stage0["start"]["correct"], final_correct=final["correct"],
                start_R2=result["start_S"], final_R2=result["final_S"],
                passes=result["passes"], tried=saved["tried"], finished=saved["finished"],
                peak_rss_bytes=max(saved["timing"]["peak_rss_bytes"],
                                   saved["timing"]["sampled_rss_bytes"]),
                returns=returns, success=success,
                failed_link=failure, compatible_spans=compatible, spans=spans)


def verdict():
    supervisor.begin(3)
    protocol = published()
    pilot_receipt = read(OUT / "PILOT.json")
    permitted = pilot_receipt["status"] == "PASS"
    path = OUT / "STAGE2.json"
    assessment = read(path) if permitted else dict(runs={})
    if permitted:
        assert assessment["status"] == "SEALED"
    prior = previous.checked_prior()
    pilots = {tag: grade_run(tag, pilot_receipt["runs"][f"pilot_{tag}"], protocol, prior)
              for tag in PILOTS}
    panel_rows = {tag: grade_run(tag, assessment["runs"][f"tail_{tag}"], protocol, prior)
                  for tag in TAGS} if permitted else {}
    random_rows = {tag: grade_run(tag, assessment["runs"][f"random_{tag}"], protocol, prior)
                   for tag in PILOTS} if permitted else {}
    null_spec = protocol["null"]
    null_case = parse(CHECK(null_spec["solver_input"]))
    null_raw = read(CHECK(null_spec["pool"]))
    null_select, _ = select(Model(null_case), null_raw["certificates"],
                            protocol["scoring"]["thresholds"])
    clean = (null_raw["status"] == "UNSAT" and not null_raw["certificates"]
             and all(value is None for value in null_select.values()))
    passed = sum(row["success"] for row in panel_rows.values())
    return supervisor.checkpoint(
        "STAGE3", status="HANDOFF" if passed >= 3 and clean else "NO_HANDOFF",
        panel_permitted=permitted, C1_passed=passed if permitted else None,
        panel=panel_rows, random=random_rows, pilot=pilots,
        null=dict(status=null_raw["status"], pool=len(null_raw["certificates"]),
                  returns=null_select, clean=clean, saved_only=True),
        seals={name: pin(OUT / name) for name in ["PILOT.json"] + (["STAGE2.json"] if permitted else [])},
        fresh_gate_credit=0)


if __name__ == "__main__":
    configure()
    stage = sys.argv[1]
    try:
        if stage in ("run", "reproduce"):
            if stage == "reproduce":
                assert REPLAY, "set TS1437_REPLAY=1 to keep original receipts intact"
                stage0()
                checks()
            if pilot():
                panel()
            else:
                supervisor.begin(2)
                supervisor.checkpoint("STAGE2", status="NOT_RUN_PILOT_STOP")
            verdict()
        else:
            {"checks": checks, "freeze": freeze, "pilot": pilot, "panel": panel,
             "verdict": verdict}[stage]()
    except Exception as error:
        supervisor.checkpoint(f"ERROR_{stage}", status="ERROR", error=repr(error))
        raise
