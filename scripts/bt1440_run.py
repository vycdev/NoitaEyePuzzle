"""Freeze, run, seal, and grade the synthetic BESTTAIL practice panel."""
from collections import Counter
from importlib.metadata import version
from pathlib import Path
import subprocess
import sys

from bt1440_pins import (CANONICAL, CHECK, OUT, PAST, PILOTS, PYTHON, REPLAY, TAGS, WORK,
                        answer_key, awake, configure, past, paths, previous, supervisor)
from bt1440_search import BUILD, LIBRARY, MESSAGES, POPS, REPAIR_SECONDS, SEED, SPAN_SECONDS, TOP, WIDTHS
from cn1420_stages import validate_witness
from lr1434_score import Model, select
from sc1409_replay_io import parse, pin, read, text_hash

SOURCES = [Path("scripts") / f"bt1440_{name}" for name in
           ("tail.cpp", "pins.py", "search.py", "checks.py", "run.py")]
DEPENDENCIES = [Path("scripts") / name for name in
                ("mb1405_moves.h", "mv1401_matching.h", "ts1437_search.py", "ts1437_pins.py",
                 "ts1437_checks.py", "lr1434_score.py", "lr1434_run.py", "cn1420_run.py",
                 "cn1420_stages.py", "sc1409_replay_io.py", "lb1394_common.py", "fg1386_run.py",
                 "nm1399_run.py", "ts1437_tail.cpp")]
THRESHOLD = 1007
PILOT_SIZES = ("whole", "32")


def timed(tag, script, args, cap, seal=2):
    return tag, [PYTHON, "-B", f"scripts/bt1440_{script}.py", *args,
                 str(awake()+cap-seal)], cap


def complete(timing):
    assert timing["reaped"] and timing["returncode"] == 0 and timing["watchdog"] is None, timing


def check_stage1():
    supervisor.begin(1)
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    CHECK(read(OUT / "STAGE0.json")["old_library"])
    build = supervisor.child("build1440", BUILD, 60)
    jobs = [timed(f"check_{mode}", "checks", [mode], 300) for mode in ("toy", "legacy")]
    timing = supervisor.children(jobs)
    for item in timing.values():
        complete(item)
    toy, legacy = (read(WORK / "outputs" / f"{mode}_checks.json") for mode in ("toy", "legacy"))
    assert toy["status"] == legacy["status"] == "PASS"
    supervisor.checkpoint("STAGE1", status="PASS", build=build,
                          compiler=subprocess.check_output(["clang++", "--version"],
                                                           text=True, timeout=30).splitlines()[0],
                          library=pin(LIBRARY), timings=timing,
                          toy_summary={k: v for k, v in toy.items() if k != "queries"} |
                                      dict(spans=len(toy["queries"]),
                                           smallest_slack=min(q["minimum_slack"] for q in toy["queries"])),
                          toy_bulk=pin(WORK / "outputs/toy_checks.json"), legacy=legacy)


def freeze():
    assert not REPLAY and not (OUT / "FREEZE.json").exists()
    supervisor.begin("1_FREEZE")
    checks = read(OUT / "STAGE1.json")
    assert checks["status"] == "PASS"
    CHECK(checks["library"], LIBRARY)
    prior = past("FREEZE")
    scoring = prior["scoring"]
    assert scoring["floor"] == -2.46 and scoring["required"] == THRESHOLD
    supervisor.checkpoint(
        "FREEZE", status="FROZEN_REUSED_PRACTICE", step=1440,
        framing="29 cards, L1249 per-letter move rule, readers supplied, names unknown; "
                "385 known prefix letters out of 1027, across nine synthetic messages.",
        source=[pin(path) for path in SOURCES + DEPENDENCIES],
        historical=[pin(PAST / f"{name}.json") for name in ("FREEZE", "PREFIX", "STAGE0", "STAGE1")],
        stage0=pin(OUT / "STAGE0.json"), stage1=pin(OUT / "STAGE1.json"),
        cases=prior["cases"], null_pool=prior["null"]["pool"], scoring=scoring,
        build=dict(command=list(map(str, BUILD)), library=pin(LIBRARY), compiler=checks["compiler"],
                   versions=dict(python=sys.version.split()[0], numpy=version("numpy"),
                                 pysat=version("python-sat"))),
        budget=dict(awake_seconds=supervisor.HARD, span_seconds=SPAN_SECONDS, popped_states=POPS,
                    case_seconds=REPAIR_SECONDS, workers=2, threads_per_worker=1,
                    disk_floor_bytes=6*supervisor.GIB, watchdog_rss_bytes=4*supervisor.GIB,
                    frontier_allocation_guard_bytes=2*supervisor.GIB),
        solver=dict(
            exterior="Fix all letters except the scheduled hidden suffix. Shared ciphertext-prefix observations stay fixed wherever supplied in another message.",
            legality="Step 1437's shared permutation domains, reader observations, glyph propagation, injective names, and lazy key-arc branching at complete texts; independently re-encrypt all nine messages.",
            frontier="Best-first by upper bound, retaining reversible state at the current shared prefix. Exact-score complete ties are lexicographic. Incomplete states with equal bound precede complete states.",
            bound="Position-specific frozen order-5 Viterbi suffix over a relaxation of root-allowed letters. At expansion constrain the next emission with propagated glyph position domains and the preceding action's supported arcs. Include fixed exterior score and conservative IEEE-754 summation padding. Carry a popped state's last upper bound if it was interrupted.",
            rank="Return up to 20 distinct complete legal fillings in exact score order. At a cap, retain the verified incumbent and report its score gap to the open frontier. The verified incumbent is the fallback, distinct from a filling emitted by the search.",
            target=f"Per pass, take the {MESSAGES} messages with lowest mean hidden R2, ties by index, and try the last {WIDTHS[0]}, {WIDTHS[1]}, and whole hidden suffix, clamped and deduplicated.",
            random=f"Uniform sampling without replacement of up to {MESSAGES} messages per pass with Random({SEED}), reset per case.",
            accept="Accept only strict improvement in unchanged whole-text hidden R2 mean with exact independent nine-message replay.",
            stop="First pass without strict improvement or case cap.",
            pool="Replace the stable R2 leader at its original index and append the best 20 distinct ranked texts across the run in R2 order, stable by discovery on ties. Skip texts already in the pool to preserve a vote per distinct text.",
            c1="Run unchanged R2, then unchanged guarded R0 only if R2 abstains. Null uses saved 1434 zero-certificate pool.",
        ),
        admission=dict(pilot="Unrestricted message 8 on EN_a and fi0, whole suffix and 32-letter suffix, each at all span caps. Panel admitted if any of these spans emits a legal filling or proves its optimum.",
                       diagnostic="Only answer-scoring diagnostics use planted suffixes. A proven optimum below a compatible legal planted tail is a failed exactness check and stops the panel.",
                       handoff="At least 3/4 at 1007 correct with full nine-message replay under C1 and clean abstaining null. The reused practice cases earn zero fresh-gate credit."))


def published():
    path = CANONICAL / "FREEZE.json"
    protocol = read(path)
    assert path.read_bytes() == previous.git_blob("origin/main", path), "push the freeze before running"
    for item in protocol["source"] + protocol["historical"] + protocol["scoring"]["assets"]:
        CHECK(item)
    for name in ("r2", "guard"):
        CHECK(protocol["scoring"][name])
    for name in ("stage0", "stage1", "null_pool"):
        CHECK(protocol[name])
    library = read(OUT / "STAGE1.json")["library"] if REPLAY else protocol["build"]["library"]
    CHECK(library, LIBRARY)
    for tag in TAGS:
        paths(tag, protocol)
        CHECK(protocol["cases"][tag]["pool"])
    return protocol


def saved_outputs(jobs):
    rows = {}
    for name, timing in supervisor.children(jobs).items():
        complete(timing)
        rows[name] = dict(timing=timing, output=pin(WORK / "outputs" / f"{name}.json"))
    return rows


def summary_span(stats):
    return {key: value for key, value in stats.items() if key not in ("input", "native", "log", "row_counts")}


def pilot():
    supervisor.begin("1_PILOT")
    protocol = published()
    runs = {}
    for size in PILOT_SIZES:
        jobs = [timed(f"pilot_{tag}_{size}", "search",
                      ["span", *paths(tag, protocol), f"pilot_{tag}_{size}", size, "-"],
                      SPAN_SECONDS+3) for tag in PILOTS]
        runs.update(saved_outputs(jobs))
        supervisor.checkpoint("PILOT_PROGRESS", status="RUNNING", runs=runs)
    supervisor.checkpoint("PILOT_SEAL", status="SEALED", runs=runs)
    checks = read(OUT / "STAGE1.json")["legacy"]["member"]
    report = {}
    for tag in PILOTS:
        packet, _, seed = paths(tag, protocol)
        case = parse(packet)
        truth = answer_key(case, tag)["plaintext"]
        base = read(seed)["witness"]["plaintext"]
        model = Model(case)
        for size in PILOT_SIZES:
            name = f"pilot_{tag}_{size}"
            source = read(CHECK(runs[name]["output"]))
            stats = source["stats"]
            m, i = source["message"]-1, source["start"]
            compatible = all(line == truth[j] for j, line in enumerate(base) if j != m)
            compatible &= base[m][:i] == truth[m][:i]
            exact = stats["proven_best"]
            proven = (source["ranked"][0]["witness"] if source["ranked"] else source["witness"]) if exact else None
            planted_score = checks[tag]["planted_R2"] if compatible else None
            if compatible:
                assert model.score(truth) == planted_score
                if exact:
                    assert stats["best_S"] >= planted_score, (name, "proven optimum below planted")
                elif stats["open_bound"] is not None:
                    assert max(stats["best_S"], stats["open_bound"]) >= planted_score, (
                        name, "frontier bound below planted")
            report[name] = summary_span(stats) | dict(
                released=source["size"], compatible=bool(compatible), planted_R2=planted_score,
                proven_best_is_planted=None if proven is None else proven["plaintext"][m][i:] == truth[m][i:],
                peak_bytes=memory(runs[name]["timing"]))
    allowed = any(row["proven_best"] or row["fillings"] for row in report.values())
    supervisor.checkpoint("PILOT", status="PASS" if allowed else "STOP_PANEL", allowed=allowed,
                          runs=report, seal=pin(OUT / "PILOT_SEAL.json"),
                          reference_nodes_per_second=417)


def panel():
    supervisor.begin(2)
    protocol = published()
    allowed = read(OUT / "PILOT.json")["allowed"]
    if not allowed:
        supervisor.checkpoint("STAGE2", status="STOPPED_AT_PILOT", runs={})
        return
    plan = [
        [("best_EN_a", "EN_a", "BESTTAIL"), ("best_cr_fi0", "cr_fi0", "BESTTAIL")],
        [("best_EN_c", "EN_c", "BESTTAIL"), ("best_cr_en1", "cr_en1", "BESTTAIL")],
        [("random_EN_a", "EN_a", "RANDOM"), ("random_cr_fi0", "cr_fi0", "RANDOM")],
    ]
    checkpoint = OUT / "PANEL_CHECKPOINT.json"
    runs = read(checkpoint)["runs"] if checkpoint.exists() else {}
    for batch in plan:
        jobs = [timed(name, "search", ["case", *paths(tag, protocol), mode, name],
                      REPAIR_SECONDS) for name, tag, mode in batch if name not in runs]
        if not jobs:
            continue
        new = saved_outputs(jobs)
        for data in new.values():
            result = read(CHECK(data["output"]))
            assert result["active"] is None and result["status"] in ("CASE_TIME", "NO_IMPROVEMENT")
        runs.update(new)
        supervisor.checkpoint("PANEL_CHECKPOINT", status="RUNNING", runs=runs)
    supervisor.checkpoint("STAGE2", status="SEALED", runs=runs, null=protocol["null_pool"])


def memory(timing):
    return max(timing["peak_rss_bytes"], timing["sampled_rss_bytes"])


def selector_notes(model, rows, scores, scoring):
    if not rows:
        return dict(reason="empty certificate pool")
    top = sorted(range(len(rows)), key=lambda i: (-scores[i]["S"], i))[:TOP]
    texts = {i: tuple(x for line in rows[i]["witness"]["plaintext"] for x in line) for i in top}
    consensus = tuple(Counter(col).most_common(1)[0][0]
                      for col in zip(*(texts[i] for i in top), strict=True))

    def distance(a, b):
        return sum(x != y for x, y in zip(a, b, strict=True))

    candidate = min(top, key=lambda i: distance(texts[i], consensus))
    disparity = max(distance(texts[candidate], texts[i]) for i in top)
    best = top[0]
    margin = scores[best]["S"] - scores[top[1]]["S"] if len(top) > 1 else None
    floor, r0_margin = scoring["floor"], scoring["r0_margin"]
    worst = model.worst(rows[best]["witness"]["plaintext"])
    worst_floor = scoring["thresholds"][model.language]
    r2_ok = disparity <= .02*len(consensus) and scores[candidate]["old4"] >= floor
    r0_ok = ((margin is None or margin > r0_margin) and
             scores[best]["old4"] >= floor and worst >= worst_floor)
    return dict(
        reason=("R2 accepted" if r2_ok else "guarded R0 accepted" if r0_ok else "both rules abstained"),
        R2=dict(spread=disparity, allowed=int(.02*len(consensus)), fourgram=scores[candidate]["old4"],
                floor=floor, passed=r2_ok),
        R0=dict(margin=margin, required_strict_margin=r0_margin, fourgram=scores[best]["old4"],
                floor=floor, worst=worst, worst_floor=worst_floor, passed=r0_ok))


def grade(tag, run, protocol):
    packet, _, seed = paths(tag, protocol)
    case, start = parse(packet), read(seed)["witness"]
    truth = answer_key(case, tag)["plaintext"]
    data = read(CHECK(run["output"]))
    old = read(OUT / "STAGE0.json")["cases"][tag]
    rows = read(CHECK(protocol["cases"][tag]["pool"]))["certificates"]
    leader = old["leader"]
    assert rows[leader]["text_sha256"] == data["start_sha256"]
    witness = data["witness"]
    digest = text_hash(witness["plaintext"])
    rows[leader] = dict(witness=witness, text_sha256=digest)
    final = validate_witness(case, rows[leader], truth)
    seen = {row["text_sha256"] for row in rows}
    appended = 0
    for row in data["top20"]:
        if row["text_sha256"] not in seen:
            validate_witness(case, row, truth)
            rows.append(row)
            seen.add(row["text_sha256"])
            appended += 1
    model = Model(case)
    choices, scores = select(model, rows, protocol["scoring"]["thresholds"])
    selector = selector_notes(model, rows, scores, protocol["scoring"])
    assert (choices["C1"] is not None) == (selector["R2"]["passed"] or selector["R0"]["passed"])
    chosen = choices["C1"]
    returned = None if chosen is None else validate_witness(case, rows[chosen], truth) | scores[chosen]
    success = returned is not None and returned["correct"] >= THRESHOLD
    assert scores[leader]["S"] == data["final_S"] >= data["start_S"] == old["start_R2"]

    from bt1440_checks import base_from_input
    changed = {m for m, (line, answer) in enumerate(zip(start["plaintext"], truth, strict=True), 1)
               if line != answer}
    spans = []
    for span in data["spans"]:
        scope, m, i = base_from_input(case, span["input"])
        assert m+1 == span["message"] and i == span["start_index"]
        exterior = scope["plaintext"]
        compatible = (exterior[m][:i] == truth[m][:i] and all(
            a == b for j, (a, b) in enumerate(zip(exterior, truth, strict=True)) if j != m))
        first = CHECK(span["log"]).read_text().splitlines()[:1]
        best = (list(map(int, first[0].split()[1:1+span["size"]])) if first else exterior[m][i:])
        exact_match = None if not span["proven_best"] else best == truth[m][i:]
        if compatible:
            if span["proven_best"]:
                assert span["best_S"] >= model.score(truth), (tag, span["number"])
            elif span["open_bound"] is not None:
                assert max(span["best_S"], span["open_bound"]) >= model.score(truth), (tag, span["number"])
        spans.append(summary_span(span) | dict(compatible=compatible, proven_best_is_planted=exact_match))
    comparable = [span for span in spans if span["compatible"]]
    failed_link = None
    if not success:
        if final["correct"] >= THRESHOLD:
            failed_link = "C1 withheld or reranked a repair above the threshold"
        elif any(s["proven_best_is_planted"] is False for s in comparable):
            failed_link = "the exact R2 optimum is a different tail"
        elif any(not s["proven_best"] for s in comparable):
            failed_link = "solve time left the optimum open"
        elif changed <= {m for sweep in data["passes"] for m in sweep} and data["status"] == "CASE_TIME":
            failed_link = "solve time ran out before reaching a compatible release"
        else:
            failed_link = "targeting missed a repair compatible with the fixed exterior"
    return dict(start_correct=old["start"]["correct"], final_correct=final["correct"],
                start_R2=data["start_S"], final_R2=data["final_S"], C1=returned, success=success,
                selector=selector, failed_link=failed_link, passes=data["passes"],
                start_error_messages=sorted(changed), status=data["status"],
                proven_optima=sum(s["proven_best"] for s in spans),
                elapsed=data["elapsed"], peak_bytes=memory(run["timing"]),
                tried=len(spans), ended_gap=spans[-1]["gap"] if spans else None,
                appended_to_pool=appended, spans=spans)


def verdict():
    supervisor.begin(3)
    protocol = published()
    panel_seal = read(OUT / "STAGE2.json")
    measurements = panel_seal["runs"]
    panel = {tag: grade(tag, measurements[f"best_{tag}"], protocol)
             for tag in TAGS if f"best_{tag}" in measurements}
    random = {tag: grade(tag, measurements[f"random_{tag}"], protocol)
              for tag in PILOTS if f"random_{tag}" in measurements}
    null = read(CHECK(protocol["null_pool"]))
    selection, _ = select(None, null["certificates"], protocol["scoring"]["thresholds"])
    clean = null["status"] == "UNSAT" and not null["certificates"] and selection["C1"] is None
    assert clean, "saved null did not abstain"
    passes = sum(row["success"] for row in panel.values()) if panel else None
    handoff = len(panel) == 4 and passes >= 3 and clean
    supervisor.checkpoint(
        "STAGE3", status="HANDOFF" if handoff else "NO_HANDOFF", C1_passes=passes,
        panel=panel, random=random, null=dict(clean=clean, pool=len(null["certificates"]),
                                             C1=selection["C1"], status=null["status"]),
        pilot=pin(OUT / "PILOT.json"), seal=pin(OUT / "STAGE2.json"), fresh_gate_credit=0)


if __name__ == "__main__":
    configure()
    stage = sys.argv[1]
    actions = {"checks": check_stage1, "freeze": freeze, "pilot": pilot,
               "panel": panel, "verdict": verdict}
    try:
        if stage == "run":
            pilot()
            panel()
            verdict()
        else:
            actions[stage]()
    except Exception as error:
        supervisor.checkpoint(f"ERROR_{stage}", status="FAIL", error=repr(error))
        raise
