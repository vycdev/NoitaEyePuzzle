"""Freeze, pilot, and grade compact integer tails on the four synthetic practice plants."""
from importlib.metadata import version
from pathlib import Path
import sys

from bt1440_run import selector_notes
from cn1420_stages import validate_witness
from lr1434_score import Model, select
from sc1409_replay_io import parse, pin, read, text_hash, write
from te1444_pins import (
    CANONICAL, CHECK, OLD, OUT, PILOTS, PYTHON, REPLAY, TAGS, WIDTHS as PILOT_WIDTHS, WORK,
    awake, best, configure, exterior, item, score_tail, supervisor,
)
from to1442_model import ROOT_SECONDS, SCALE, SHUFFLE_SEED, SOLVER_SEED, weights
from to1442_run import match_span, rss, span_summary
from to1442_search import (
    CASE_SECONDS, FIRST_SECONDS, LATER_SECONDS, SPAN_SECONDS, TIME_SLACK, TOP, WIDTHS,
    anchor, collect_span, ranks,
)

PILOT_SECONDS = 600
REQUIRED = 1007
BIGRAM_MODE = "TAILOPT"  # Historical mode name for the unchanged bigram weight table.
SOURCES = [Path("scripts") / f"te1444_{name}.py"
           for name in ("pins", "model", "checks", "checkrun", "search", "run")]


def output(name):
    return WORK / "outputs" / (name + ".json")


def runtime():
    return dict(python=sys.version.split()[0], ortools=version("ortools"),
                pysat=version("python-sat"), numpy=version("numpy"))


def freeze():
    supervisor.begin("1_FREEZE")
    assert not REPLAY and not (OUT / "FREEZE.json").exists()
    for name in ("STAGE0", "STAGE1"):
        assert read(OUT / f"{name}.json")["status"] == "PASS"
    old = read(OLD / "FREEZE.json")
    precheck = read(OUT / "STAGE0.json")
    supervisor.checkpoint(
        "FREEZE", status="FROZEN_SYNTHETIC_PRACTICE", sources=[pin(p) for p in SOURCES],
        receipts=[pin(OUT / f"{name}.json") for name in ("START", "STAGE0", "STAGE1")],
        prior=pin(OLD / "FREEZE.json"), versions=runtime(), cases=old["cases"], scoring=old["scoring"],
        root=old["root"], null_pool=old["null_pool"],
        framing=dict(cards=29, letters=27, known_prefix_letters=385, total=1027, supplied_readers=True,
                     fixed_exterior="Current leader's letters and shared observed prefixes. All names and "
                                    "rows stay variable wherever the exact rooted domains allow."),
        encoding="Card-at-position integer vectors with AllDifferent and element transport. An open row's "
                 "identity/triangle/two-swap menu is encoded by endpoint and image element channels plus "
                 "moved-position counts. Full concrete leader solution as a hint on rank one.",
        objective=dict(scale=SCALE, shuffle_seed=SHUFFLE_SEED, order=2,
                       weights_sha256=precheck["weights_sha256"],
                       definition="Unchanged 1442 conditional bigram integer sum, including the boundary pair."),
        search=dict(workers=2, threads_per_worker=1, memory_bytes_per_worker=4 << 30,
                    disk_floor_bytes=6 << 30, hard_awake_seconds=10800, random_seed=SOLVER_SEED,
                    root_seconds=ROOT_SECONDS, absolute_gap=0, relative_gap=0, solver_memory_mb=3800,
                    probing=0, symmetry=0, linearization=0, hint="full leader on rank one",
                    acceptance="Exact replay of nine messages, then strict whole-text R2 gains.",
                    target="1437 stable three lowest mean hidden R2 messages per pass. In order, "
                           "release 16, 32, and the whole hidden suffix, clamped and deduplicated.",
                    panel_initial_solve=FIRST_SECONDS, panel_later_solve=LATER_SECONDS,
                    panel_span_seconds=SPAN_SECONDS, panel_case_seconds=CASE_SECONDS, panel_top_per_span=TOP,
                    panel_rank="Successive optimization with plaintext-tail blocks. Mark exact ranks only "
                               "through the last consecutive OPTIMAL status. Log best-found tails otherwise.",
                    pool="Replace the stable R2 leader at its original pool index and append the best 20 "
                         "distinct returns by exact R2 if absent. Apply frozen C1 and guards."),
        pilot=dict(seconds=PILOT_SECONDS, widths=PILOT_WIDTHS, message=8, cases=PILOTS,
                   gate="Both EN_a releases build below the 4 GiB watchdog and either has a legal return, "
                        "or fi0 has a legal return scoring at least its planted value or proves optimum."),
        panel=dict(cases=TAGS, shuffled=PILOTS, saved_null=True,
                   handoff="At least 3 of 4 C1 outputs with >=1007 correct and exact re-encryption, "
                           "and the saved null abstains. Reused practice earns zero fresh-gate credit."))


def published():
    path = CANONICAL / "FREEZE.json"
    assert path.read_bytes() == best.previous.git_blob("origin/main", path), "push the freeze before pilot"
    config = read(path)
    prior = read(CHECK(config["prior"]))
    for spec in config["sources"] + config["scoring"]["assets"] + prior["sources"]:
        CHECK(spec)
    for spec in (config["root"], config["scoring"]["guard"], config["scoring"]["r2"]):
        CHECK(spec)
    assert runtime() == config["versions"]
    if not REPLAY:
        for spec in config["receipts"]:
            CHECK(spec)
    else:
        assert read(OUT / "STAGE1.json")["status"] == "PASS"
    return config


def job(config, name, packet, seed, mode, cap, message, width, pilot=False):
    end = awake() + cap - .35
    return name, [PYTHON, "-B", "scripts/te1444_search.py", packet, seed, mode, output(name),
                  config["root"]["path"], str(end), str(message), str(width),
                  "pilot" if pilot else "panel"], cap


def run_jobs(jobs):
    timings = supervisor.children(jobs)
    for name, timing in timings.items():
        assert timing["reaped"] and (timing["returncode"] == 0 or timing["watchdog"]), timing
        assert output(name).exists() or timing["watchdog"], timing
    return timings


def seal(name, timing):
    return dict(output=pin(output(name)) if output(name).exists() else None, timing=timing)


def pilot():
    supervisor.begin(2)
    config = published()
    runs = {}
    for width in PILOT_WIDTHS:
        jobs = [job(config, f"pilot_{tag}_{width}", *item(tag, config), BIGRAM_MODE,
                    PILOT_SECONDS, 8, width, pilot=True) for tag in PILOTS]
        runs.update({name: seal(name, timing) for name, timing in run_jobs(jobs).items()})
        supervisor.checkpoint("PILOT_PROGRESS", status="RUNNING", runs=runs)
    supervisor.checkpoint("PILOT_SEAL", status="SEALED", runs=runs)
    start = read(OUT / "STAGE0.json")
    old = read(OLD / "PILOT.json")["runs"]
    rows = {}
    for tag in PILOTS:
        case = parse(item(tag, config)[0])
        truth = best.answer_key(case, tag)["plaintext"]
        for width in PILOT_WIDTHS:
            name = f"pilot_{tag}_{width}"
            run = runs[name]
            timing = run["timing"]
            row = dict(tag=tag, width=width, candidates=0, best_proven=False, first_legal_seconds=None,
                       best_objective=None, built_seconds=None,
                       planted_objective=start["cases"][tag]["planted_objectives"][width],
                       peak_bytes=rss(timing), elapsed_seconds=timing["elapsed_seconds"],
                       watchdog=timing["watchdog"], old=dict(peak_bytes=old[name]["peak_bytes"],
                           size=old[name]["size"], best_objective=old[name]["best_objective"]))
            if run["output"]:
                span = collect_span(CHECK(run["output"]), PILOT_SECONDS, timing["watchdog"])
                for cert in span["candidates"]:
                    validate_witness(case, cert)
                row.update(span_summary(span), planted=match_span(span, truth))
            else:
                row["status"] = "WATCHDOG_BEFORE_SNAPSHOT"
            if row["best_proven"] and row["planted_objective"] is not None:
                assert row["best_objective"] >= row["planted_objective"]
            rows[name] = row
    english = [r for r in rows.values() if r["tag"] == "EN_a"]
    finnish = [r for r in rows.values() if r["tag"] == "cr_fi0"]
    build_checks = read(OUT / "STAGE1.json")["cases"]
    builds = all(build_checks[f"member_EN_a_{width}"]["build_peak_bytes"] < 4 << 30 and
                 rows[f"pilot_EN_a_{width}"]["built_seconds"] is not None for width in PILOT_WIDTHS)
    en_legal = any(r["candidates"] for r in english)
    fi_reaches = any(r["best_objective"] is not None and r["best_objective"] >= r["planted_objective"]
                     for r in finnish)
    fi_proof = any(r["best_proven"] for r in finnish)
    allowed = builds and (en_legal or fi_reaches or fi_proof)
    objective_proxy = any(r["best_proven"] and r["best_objective"] > r["planted_objective"]
                          for r in finnish)
    link = ("bigram objective proxy" if objective_proxy else "model size" if not builds else
            "solver time" if not allowed else None)
    supervisor.checkpoint("STAGE2", status="GO_PANEL" if allowed else "STOP_PANEL", runs=rows,
                          en_builds_under_4_GiB=builds, en_legal=en_legal, fi_reaches=fi_reaches,
                          fi_proof=fi_proof, allowed=allowed, remaining_link=link)


class Practice:
    def __init__(self, config, tag, mode):
        self.config = config
        self.name = ("shuffled" if mode == "SHUFFLED" else "compact") + "_" + tag
        self.mode = mode
        self.packet, seed = item(tag, config)
        self.case = parse(self.packet)
        self.model = Model(self.case)
        self.key = read(seed)["witness"]
        self.value = self.model.score(self.key["plaintext"])
        self.previous = None
        self.spent = 0
        self.peak = 0
        self.queue, self.passes, self.seals = [], [], []
        self.candidates = {}
        self.status = "RUNNING"

    def snapshot(self):
        top = sorted(self.candidates.values(), key=lambda row: -row["R2"])[:TOP]
        write(output(self.name), dict(status=self.status, witness=self.key, final_R2=self.value,
                                     top20=top, passes=self.passes, repair_seconds=self.spent))
        return dict(output=pin(output(self.name)), spans=self.seals, peak_bytes=self.peak)

    def next(self):
        if self.status != "RUNNING":
            return None
        case_left = CASE_SECONDS - self.spent - .25
        run_left = supervisor.deadline() - awake() - supervisor.RESERVE - 8
        cap = min(SPAN_SECONDS, case_left, run_left)
        if cap < TIME_SLACK + 2:
            self.status = "HARD_CAP" if cap == run_left else "CASE_CAP"
            return None
        if not self.queue:
            if self.value == self.previous:
                self.status = "NO_IMPROVEMENT"
                return None
            self.previous = self.value
            targets = ranks(self.model, self.key)
            self.passes.append([m+1 for m in targets])
            for m in targets:
                anchors = {}
                for width in (*WIDTHS, "whole"):
                    anchors.setdefault(anchor(self.case, self.key, m, width), str(width))
                self.queue.extend((m, width) for width in anchors.values())
        message, width = self.queue.pop(0)
        name = f"{self.name}_span{len(self.seals)+1:03}"
        seed = WORK / "inputs" / (name + ".json")
        write(seed, dict(witness=self.key))
        self.active = (message, anchor(self.case, self.key, message, width))
        return job(self.config, name, self.packet, seed, self.mode, cap, message+1, width)

    def accept(self, timing):
        self.spent += timing["elapsed_seconds"]
        self.peak = max(self.peak, rss(timing))
        assert self.spent <= CASE_SECONDS
        name = timing["tag"]
        dest = output(name)
        message, start = self.active
        if not dest.exists():
            text = self.key["plaintext"]
            write(dest, dict(status="WATCHDOG_BEFORE_SNAPSHOT", message=message+1, start=start,
                             release=len(text[message])-start, outside_SHA256=text_hash(exterior(text, message, start)),
                             candidates=[], active_incumbent=None, solves=[], best_proven=False, proven_ranks=0,
                             exhausted=False, first_legal_seconds=None, seconds=timing["elapsed_seconds"]))
        span = collect_span(dest, timing["cap_seconds"], timing["watchdog"])
        assert (span["message"], span["start"]) == (message+1, start)
        for row in span["candidates"]:
            validate_witness(self.case, row)
            self.candidates.setdefault(row["text_sha256"], row)
        top = max(span["candidates"], key=lambda row: row["R2"], default=None)
        improved = top is not None and top["R2"] > self.value
        if improved:
            self.key, self.value = top["witness"], top["R2"]
        self.seals.append(seal(name, timing) | {"accepted": improved})


def panel():
    supervisor.begin(3)
    config = published()
    if not read(OUT / "STAGE2.json")["allowed"]:
        supervisor.checkpoint("STAGE3", status="STOPPED_AT_PILOT", runs={}, null=config["null_pool"])
        return
    results = {}
    for mode, tags in ((BIGRAM_MODE, PILOTS), (BIGRAM_MODE, ("EN_c", "cr_en1")), ("SHUFFLED", PILOTS)):
        arms = [Practice(config, tag, mode) for tag in tags]
        while True:
            batch = [(arm, cfg) for arm in arms if (cfg := arm.next()) is not None]
            if not batch:
                break
            times = run_jobs([cfg for _, cfg in batch])
            for arm, (name, _, _) in batch:
                arm.accept(times[name])
            write(output("PANEL_PROGRESS"), results | {arm.name: arm.snapshot() for arm in arms})
        results.update({arm.name: arm.snapshot() for arm in arms})
        supervisor.checkpoint("PANEL_PROGRESS", status="RUNNING", runs=results)
    supervisor.checkpoint("STAGE3", status="SEALED", runs=results, null=config["null_pool"])


def grade_case(tag, config, sealed, mode):
    packet, seed = item(tag, config)
    case, leader = parse(packet), read(seed)["witness"]
    truth = best.answer_key(case, tag)["plaintext"]
    baseline = read(OUT / "STAGE0.json")["cases"][tag]
    model = Model(case)
    pool = read(CHECK(config["cases"][tag]["pool"]))["certificates"]
    index = baseline["leader"]
    assert pool[index]["witness"] == leader
    run = read(CHECK(sealed["output"])) if sealed else dict(
        witness=leader, top20=[], status="NOT_RUN", repair_seconds=0, passes=[])
    final = run["witness"]
    cert = dict(witness=final, text_sha256=text_hash(final["plaintext"]))
    grade = validate_witness(case, cert, truth)
    pool[index] = cert
    seen = {row["text_sha256"] for row in pool}
    added = 0
    for row in run["top20"]:
        if row["text_sha256"] not in seen:
            validate_witness(case, row)
            pool.append(row)
            seen.add(row["text_sha256"])
            added += 1
    decisions, scored = select(model, pool, config["scoring"]["thresholds"])
    detail = selector_notes(model, pool, scored, config["scoring"])
    c1 = None if (selected := decisions["C1"]) is None else validate_witness(case, pool[selected], truth)
    assert (c1 is not None) == (detail["R2"]["passed"] or detail["R0"]["passed"])
    passing = c1 is not None and c1["correct"] >= REQUIRED
    scores = weights(case, mode)
    all_tails = set()
    spans = []
    for spec in sealed["spans"] if sealed else []:
        timing = spec["timing"]
        span = collect_span(CHECK(spec["output"]), timing["cap_seconds"], timing["watchdog"])
        for row in span["candidates"]:
            validate_witness(case, row)
            all_tails.add(row["text_sha256"])
        diagnostic = match_span(span, truth)
        if diagnostic["compatible"]:
            value = score_tail(scores, truth[span["message"]-1], span["start"])
            diagnostic.update(objective=value, observed_above=sum(c["objective"] > value for c in span["candidates"]))
            if span["best_proven"]:
                assert span["candidates"][0]["objective"] >= value
        spans.append(span_summary(span) | dict(accepted=spec["accepted"],
                                                peak_bytes=rss(timing), planted=diagnostic))
    compatible = [span for span in spans if span["planted"]["compatible"]]
    failed = None
    if not passing:
        if not sealed:
            failed = "panel stopped at pilot"
        elif grade["correct"] >= REQUIRED or any(s["planted"]["full_text"] for s in compatible):
            failed = "selection"
        elif any(s["planted"]["observed_above"] >= TOP for s in compatible):
            failed = "bigram objective ranks the planted tail below twenty returns"
        elif not compatible:
            failed = "fixed exterior or targeting excludes the planted whole text"
        elif all(s.get("status") == "WATCHDOG_MEMORY" for s in compatible):
            failed = "model memory"
        else:
            failed = "solver budget left planted rank or recovery unresolved"
    final_r2 = model.score(final["plaintext"])
    assert final_r2 >= baseline["start_R2"] and final_r2 == run.get("final_R2", final_r2)
    return dict(status=run["status"], start_correct=baseline["start"]["correct"], final_correct=grade["correct"],
                start_R2=baseline["start_R2"], final_R2=final_r2, baseline_C1=baseline["C1"], C1=c1,
                accepted=passing, selector=detail, failure=failed, starts=run["passes"], spans=spans,
                legal_tails=len(all_tails), proven_optima=sum(s["best_proven"] for s in spans),
                peak_bytes=sealed["peak_bytes"] if sealed else None, repair_seconds=run["repair_seconds"],
                pool_added=added)


def grade():
    supervisor.begin(4)
    config = published()
    panel_result = read(OUT / "STAGE3.json")
    assert panel_result["status"] in ("SEALED", "STOPPED_AT_PILOT")
    saved = read(CHECK(panel_result["null"]))
    assert saved["status"] == "UNSAT" and not saved["certificates"]
    null_decisions, _ = select(Model(parse(item("EN_a", config)[0])), saved["certificates"],
                               config["scoring"]["thresholds"])
    null_clean = null_decisions["C1"] is None
    assert null_clean
    ran = panel_result["status"] == "SEALED"
    arms = panel_result["runs"]
    panels = {tag: grade_case(tag, config, arms.get("compact_" + tag), BIGRAM_MODE) for tag in TAGS}
    shuffled = {tag: grade_case(tag, config, arms["shuffled_" + tag], "SHUFFLED") for tag in PILOTS} if ran else {}
    hits = sum(row["accepted"] for row in panels.values()) if ran else None
    handoff = ran and hits >= 3 and null_clean
    row = supervisor.checkpoint("STAGE4", status="HANDOFF" if handoff else "NO_HANDOFF", panel_ran=ran,
                                C1_98=hits, panel=panels, shuffled=shuffled,
                                null=dict(clean=null_clean, certificates=len(saved["certificates"]), C1=None),
                                fresh_gate_credit=0)
    if handoff:
        write(OUT / "GATE_HANDOFF.json", dict(status="DRAFT_NOT_SUBMITTED", practice=pin(OUT / "STAGE4.json"),
              method=pin(CANONICAL / "FREEZE.json"), rule="Fresh, segregated planted answers. Freeze framing, "
              "solver, budget and matched nulls before generation. Seal before reveal. Require >=98% correct "
              "and certified ciphertext equivalence in >=3 of 4 with exactly re-encrypting keys and clean nulls. "
              "One Eye run only if that fresh gate passes under the same settings."))
    return row


def close():
    supervisor.begin("4_CLOSEOUT")
    files = [pin(path) for sub in ("inputs", "outputs", "stock") for path in sorted((WORK / sub).rglob("*"))
             if path.is_file()]
    write(OUT / "BULK_MANIFEST.json", dict(files=files, total_bytes=sum(p["bytes"] for p in files),
          regeneration=[
              "export TE1444_REPLAY=verify1444 OPENBLAS_NUM_THREADS=1",
              f"{PYTHON} -B scripts/te1444_pins.py",
              f"{PYTHON} -B scripts/te1444_checkrun.py",
              f"for stage in pilot panel grade close; do {PYTHON} -B scripts/te1444_run.py \"$stage\" || break; done",
          ], dependencies="Pinned synthetic practice packets, 1442 root library and outputs, "
                          "1437 evaluator files and frozen language tables. Replays use ignored storage. "
                          "Wall-capped candidates and timing hashes can vary with shared-machine load."))
    supervisor.checkpoint("CLOSEOUT", status="PASS", manifest=pin(OUT / "BULK_MANIFEST.json"),
                          grading=pin(OUT / "STAGE4.json"))


if __name__ == "__main__":
    configure()
    stage, = sys.argv[1:]
    assert stage in ("freeze", "pilot", "panel", "grade", "close")
    try:
        globals()[stage]()
    except Exception as error:
        supervisor.checkpoint(f"ERROR_{stage}", status="ERROR", error=repr(error))
        raise
