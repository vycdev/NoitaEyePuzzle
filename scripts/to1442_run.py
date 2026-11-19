"""Freeze, run, seal and grade the bounded synthetic TAILOPT experiments."""
from importlib.metadata import version
from hashlib import sha256
from pathlib import Path
import argparse
import json
import sys

from bt1440_run import selector_notes
from cn1420_stages import validate_witness
from lr1434_score import Model, select
from sc1409_replay_io import parse, pin, read, text_hash, write
from to1442_checks import TOYS, TOY_SEED
from to1442_model import ROOT_SECONDS, SCALE, SHUFFLE_SEED, SOLVER_SEED, weights
from to1442_pins import (CANONICAL, CHECK, OUT, PILOTS, PYTHON, REPLAY, TAGS, WORK,
                         awake, best, configure, historical, supervisor)
from to1442_search import (CASE_SECONDS, FIRST_SECONDS, LATER_SECONDS, LIBRARY,
                           MESSAGES, SPAN_SECONDS, TIME_SLACK, TOP, WIDTHS, anchor, collect_span, ranks)

PILOT_WIDTHS = ("whole", "32")
LIMIT = 1007
ROOT_CPP = WORK / "stock" / "to1442_root_export.cpp"
OUTPUTS = WORK / "outputs"
REFERENCE = best.CANONICAL / "FREEZE.json"
SOURCES = [Path("scripts") / name for name in (
    "to1442_pins.py", "to1442_root.cpp", "to1442_model.py", "to1442_search.py",
    "to1442_checks.py", "to1442_run.py")]
DEPENDS = [Path("scripts") / name for name in (
    "bt1440_pins.py", "bt1440_checks.py", "bt1440_run.py", "bt1440_search.py",
    "ts1437_pins.py", "ts1437_search.py", "ts1437_checks.py", "lr1434_run.py",
    "lr1434_repair.py", "lr1434_toys.py", "cn1420_stages.py", "cn1420_run.py", "sc1409_replay_io.py",
    "cg1426_pool.py", "sc1409_sat.py", "sc1409_replay_sat.py", "nm1399_run.py",
    "lr1434_score.py", "lb1394_common.py", "mb1405_decode.cpp", "mb1405_moves.h",
    "mb1405_transport.h", "mv1401_matching.h", "tt1298_search.cpp")]


def item(tag, protocol):
    packet, _, seed = best.paths(tag, protocol)
    return packet, seed


def output(name):
    return OUTPUTS / f"{name}.json"


def check_job(name, variant, packet, args, cap):
    return name, [PYTHON, "-B", "scripts/to1442_checks.py", variant, packet,
                  output(name), *args], cap


def run_checks(jobs):
    timings = supervisor.children(jobs)
    for name, timing in timings.items():
        assert timing["returncode"] == 0 and timing["watchdog"] is None, timing
        assert read(output(name))["status"] == "PASS", name
    return timings


def completed_timing(name):
    path = OUTPUTS / f"{name}.timing.json"
    if path.exists():
        timing = read(path)
        assert timing["reaped"]
        CHECK(timing["log"])
        return timing
    return None


def build():
    supervisor.begin("1_BUILD")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    source = Path("scripts/mb1405_decode.cpp").read_text()
    old = "for(int p=0;p<a+1;++p)for(int r=0;r<n;++r)"
    assert source.count(old) == 1
    ROOT_CPP.write_text(source.replace(old, "for(int p=0;p<a+states;++p)for(int r=0;r<n;++r)"))
    native = read("results/satmove83_1408_20261118/STAGE1.json")
    CHECK(native["generated_source"], ROOT_CPP)
    command = ["clang++", "-std=c++17", "-O3", "-Wno-deprecated-declarations", "-dynamiclib",
               "-I", "scripts", "-I", ROOT_CPP.parent, "scripts/to1442_root.cpp", "-o", LIBRARY]
    timing = supervisor.child("root_build", command, 90)
    protocol = read(REFERENCE)
    sizes = {}
    for width in PILOT_WIDTHS:
        names, jobs = [], []
        for tag in PILOTS:
            packet, seed = item(tag, protocol)
            name = f"size_{tag}_{width}"
            names.append(name)
            jobs.append(check_job(name, "size", packet, [seed, width], 300))
        timings = run_checks(jobs)
        sizes.update({name: read(output(name)) | {"timing": timings[name]} for name in names})
    supervisor.checkpoint("MODEL_SIZES", status="PASS", models=sizes, root=pin(LIBRARY),
                          root_source=pin(ROOT_CPP), build=timing,
                          objective_choice="Bigram. Even within the 2M variable limit, trigram "
                          "conjunctions add many more constraints and break the matched pair-permutation control.")


def check():
    supervisor.begin("1_CHECK")
    sizes = read(OUT / "MODEL_SIZES.json")
    assert sizes["status"] == "PASS"
    CHECK(sizes["root"], LIBRARY)
    protocol = read(REFERENCE)
    toy_timing = completed_timing("toys")
    if not toy_timing or toy_timing["returncode"] != 0 or not output("toys").exists():
        toy_timing = run_checks([check_job("toys", "toys", item("EN_a", protocol)[0], [], 420)])["toys"]
    toy_data = read(output("toys"))
    assert toy_data["status"] == "PASS" and toy_data["seed"] == TOY_SEED
    assert len(toy_data["trials"]) == TOYS and toy_timing["watchdog"] is None
    audits = {}
    for width in PILOT_WIDTHS:
        jobs, inputs, timings = [], {}, {}
        for tag in PILOTS:
            packet, seed = item(tag, protocol)
            path = WORK / "inputs" / f"member_{tag}.json"
            write(path, best.answer_key(parse(packet), tag))
            name = f"member_{tag}_{width}"
            inputs[name] = packet, seed, path
            timing = completed_timing(name)
            if timing is None:
                jobs.append(check_job(name, "member", packet, [seed, width, path], 300))
            else:
                timings[name] = timing
        if jobs:
            timings.update(supervisor.children(jobs))
        for name, timing in timings.items():
            row = read(output(name)) if output(name).is_file() else {}
            size_name = name.replace("member_", "size_", 1)
            if timing["returncode"] == 0 and row.get("status") == "PASS":
                assert row["size"] == sizes["models"][size_name]["size"]
                audits[name] = row["membership"] | {"timing": timing}
            else:
                capped = (timing["watchdog"] or row.get("status") == "MEMBER_CAPPED" or
                          "status: UNKNOWN" in CHECK(timing["log"]).read_text())
                assert capped, timing
                packet, seed, answer = inputs[name]
                root = output(size_name).with_suffix(".root.json")
                fallback = name + "_fixed"
                timed = run_checks([check_job(fallback, "member_fixed", packet,
                                              [seed, width, answer, root], 75)])
                audits[name] = read(output(fallback))["membership"] | dict(
                    timing=timed[fallback], complete_model_attempt=timing)
    supervisor.checkpoint("STAGE1", status="PASS", toys=toy_data,
                          toy_timing=toy_timing, membership=audits,
                          model_sizes=pin(OUT / "MODEL_SIZES.json"))


def freeze():
    supervisor.begin("1_FREEZE")
    assert not REPLAY, "replays use the published freeze"
    assert not (OUT / "FREEZE.json").exists()
    for name in ("STAGE0", "STAGE1", "MODEL_SIZES"):
        assert read(OUT / f"{name}.json")["status"] == "PASS"
    old = historical(best.CANONICAL, "FREEZE", "85e762092")
    weights_sha = {}
    for tag in PILOTS:
        case = parse(item(tag, old)[0])
        language = old["cases"][tag]["language"]
        weights_sha[language] = {mode: sha256(json.dumps(weights(case, mode)).encode()).hexdigest()
                                 for mode in ("TAILOPT", "SHUFFLED")}
    supervisor.checkpoint(
        "FREEZE", status="FROZEN_SYNTHETIC_PRACTICE", sources=[pin(p) for p in SOURCES + DEPENDS],
        receipts=[pin(OUT / f"{name}.json") for name in ("STAGE0", "STAGE1", "MODEL_SIZES")],
        dependencies=[pin(REFERENCE), pin(best.PAST / "FREEZE.json"),
                      pin(Path("results/clauseguide_1426_20261118/FREEZE.json"))],
        root=pin(LIBRARY), root_source=pin(ROOT_CPP),
        cases=old["cases"], scoring=old["scoring"], null_pool=old["null_pool"],
        versions=dict(python=sys.version.split()[0], ortools=version("ortools"),
                      pysat=version("python-sat"), numpy=version("numpy")),
        framing="L1249, 29 cards, 27 letters, readers supplied, names unknown, "
                "nine resets, known prefix 385/1027 on each saved practice packet.",
        exterior="Use the current certified text for all letters outside the one released suffix. "
                 "Share exact-ciphertext-prefix emissions, including forced occurrences outside the span. "
                 "Propagate the scoped prefixes through the pinned 1420 native root, then materialize "
                 "the complete 1426 sparse-prefix/thin-suffix CNF in CP-SAT.",
        objective=dict(order=2, weights="Frozen order-two conditional natural-log block of S_en/S_fi. "
                       "Scale then round, ties to even. Score each released position with its "
                       "immediate predecessor, including the fixed boundary. Exterior terms are constant.",
                       scale=SCALE, shuffle="Python Random shuffle over the 729 flattened pair weights.",
                       shuffle_seed=SHUFFLE_SEED, weights_sha256_json=weights_sha),
        search=dict(initial_seed=SOLVER_SEED, unknown_retry_seed=SOLVER_SEED+1,
                    workers=2, threads_per_child=1, root_seconds=ROOT_SECONDS, span_seconds=SPAN_SECONDS,
                    first_solve_seconds=FIRST_SECONDS, later_solve_seconds=LATER_SECONDS,
                    repair_seconds=CASE_SECONDS, hard_awake_seconds=supervisor.HARD,
                    memory_bytes_per_child=4*supervisor.GIB, disk_floor_bytes=6*supervisor.GIB,
                    cp_sat=dict(max_memory_in_mb=3800, linearization_level=1,
                                symmetry_level=0, cp_model_probing_level=0),
                    absolute_gap=0, relative_gap=0, key_or_tail_hints=False, top=TOP,
                    rank="Solve, independently replay all nine, then block the suffix's letters. "
                         "Retry an UNKNOWN once with the alternate seed if time remains. "
                         "An OPTIMAL run certifies its rank if all preceding ranks were proven. "
                         "Rerank returned suffixes by exact whole-text R2, stable on ties.",
                    repair="Each pass targets the three lowest mean hidden R2 messages, ties by index. "
                           "Release the last 16, 32 and whole hidden suffix in order, clamped/deduplicated. "
                           "Accept strict whole-text R2 gains after full replay. Stop on a flat pass or cap. "
                           "Use a separate reaped worker for each span and charge all of its elapsed awake "
                           "time to the plant's budget, including startup and any watchdog cap.",
                    pool="Replace the saved stable R2 leader at its original index, then add the run's "
                         "best 20 distinct candidates by exact R2, skipping texts already in the pool."),
        pilot=dict(messages=[8], widths=PILOT_WIDTHS, tags=PILOTS,
                   require="At least one solver-returned legal filling on the four unrestricted pilot spans."),
        panel=dict(tags=TAGS, shuffled=PILOTS, null="saved practice 1400 null and 1434 pool",
                   verdict="C1 must return >=1007/1027 with independent replay on at least 3/4 plants "
                           "and abstain on the null before proposing a sealed fresh gate."))


def published():
    path = CANONICAL / "FREEZE.json"
    assert path.read_bytes() == best.previous.git_blob("origin/main", path), "publish the freeze first"
    protocol = read(path)
    for spec in protocol["sources"] + protocol["dependencies"] + protocol["scoring"]["assets"]:
        CHECK(spec)
    assert protocol["versions"] == dict(python=sys.version.split()[0], ortools=version("ortools"),
                                         pysat=version("python-sat"), numpy=version("numpy"))
    if REPLAY:
        CHECK(read(OUT / "MODEL_SIZES.json")["root"], LIBRARY)
        assert read(OUT / "STAGE1.json")["status"] == "PASS"
    else:
        for spec in protocol["receipts"]:
            CHECK(spec)
        CHECK(protocol["root"], LIBRARY)
    return protocol


def job(name, packet, seed, mode, cap, message, width):
    end = awake() + cap - .35
    return name, [PYTHON, "-B", "scripts/to1442_search.py", packet, seed, mode,
                  output(name), str(end), str(message), width], cap


def run_jobs(jobs):
    timings = supervisor.children(jobs)
    for name, timing in timings.items():
        assert timing["reaped"] and (timing["returncode"] == 0 or timing["watchdog"]), timing
        assert output(name).is_file() or timing["watchdog"], timing
    return timings


def rss(timing):
    return max(timing["peak_rss_bytes"], timing["sampled_rss_bytes"])


def match_span(span, truth):
    message, start = span["message"]-1, span["start"]
    suffix = truth[message][start:]
    outside = [body if i != message else body[:start] for i, body in enumerate(truth)]
    matches = [c for c in span["candidates"] if c["tail"] == suffix]
    assert len(matches) <= 1
    score_order = sorted(span["candidates"], key=lambda c: -c["objective"])
    r2_order = sorted(span["candidates"], key=lambda c: -c["R2"])
    found = matches[0] if matches else None
    return dict(compatible=text_hash(outside) == span["outside_SHA256"],
                objective_rank=score_order.index(found)+1 if found else None,
                R2_rank=r2_order.index(found)+1 if found else None,
                proof_rank=span["candidates"].index(found)+1 if found and
                span["candidates"].index(found) < span["proven_ranks"] else None,
                full_text=bool(found and found["witness"]["plaintext"] == truth))


def pilot():
    supervisor.begin("1_PILOT")
    protocol = published()
    runs = {}
    for width in PILOT_WIDTHS:
        jobs = [job(f"pilot_{tag}_{width}", *item(tag, protocol), "TAILOPT",
                    SPAN_SECONDS, 8, width) for tag in PILOTS]
        for name, timing in run_jobs(jobs).items():
            runs[name] = dict(timing=timing, output=pin(output(name)) if output(name).exists() else None)
        supervisor.checkpoint("PILOT_PROGRESS", status="RUNNING", runs=runs)
    supervisor.checkpoint("PILOT_SEAL", status="SEALED", runs=runs)
    report = {}
    checks = read(OUT / "STAGE1.json")["membership"]
    for tag in PILOTS:
        packet, _ = item(tag, protocol)
        case = parse(packet)
        truth = best.answer_key(case, tag)["plaintext"]
        for width in PILOT_WIDTHS:
            name = f"pilot_{tag}_{width}"
            timing = runs[name]["timing"]
            if runs[name]["output"] is None:
                report[name] = dict(status="WATCHDOG_BEFORE_SNAPSHOT", candidates=0,
                                    peak_bytes=rss(timing), first_legal_seconds=None, best_proven=False)
                continue
            span = collect_span(CHECK(runs[name]["output"]), SPAN_SECONDS, timing["watchdog"])
            diagnostic = match_span(span, truth)
            membership = checks[f"member_{tag}_{width}"]
            assert diagnostic["compatible"] == membership["compatible"]
            if span["best_proven"] and diagnostic["compatible"]:
                assert span["candidates"][0]["objective"] >= membership["objective"]
            report[name] = span_summary(span) | dict(planted=diagnostic,
                                                      planted_objective=membership["objective"],
                                                      peak_bytes=rss(timing))
    allowed = any(row["candidates"] for row in report.values())
    supervisor.checkpoint("PILOT", status="PASS" if allowed else "STOP_PANEL", allowed=allowed, runs=report)


def span_summary(span):
    row = {k: v for k, v in span.items() if k not in ("candidates", "size", "outside_SHA256")}
    row["size"] = {k: v for k, v in span.get("size", {}).items() if k != "key_and_prefix"}
    row["candidates"] = len(span["candidates"])
    row["distinct_from_incumbent"] = sum(r["text_sha256"] != span.get("seed_SHA256")
                                         for r in span["candidates"])
    row["unique_objective_scores"] = len({r["objective"] for r in span["candidates"]})
    row["best_R2"] = max((r["R2"] for r in span["candidates"]), default=None)
    row["best_objective"] = max((r["objective"] for r in span["candidates"]), default=None)
    return row


class Practice:
    """Keep a plant's current certificate and charge each watched span to it."""

    def __init__(self, tag, mode, protocol):
        self.mode = mode
        self.name = f"{mode.lower()}_{tag}"
        self.packet, seed = item(tag, protocol)
        self.case = parse(self.packet)
        self.model = Model(self.case)
        self.witness = read(seed)["witness"]
        self.value = self.model.score(self.witness["plaintext"])
        self.row = dict(status="RUNNING", start_R2=self.value,
                        start_sha256=text_hash(self.witness["plaintext"]), passes=[], spans=[])
        self.spent = 0.0
        self.pending = []
        self.previous = None
        self.all_candidates = {}
        self.seals = []
        self.peak = 0

    def snapshot(self):
        top = sorted(self.all_candidates.values(), key=lambda c: -c["R2"])[:TOP]
        write(output(self.name), self.row | dict(witness=self.witness, top20=top,
                                                final_R2=self.value, repair_seconds=self.spent))

    def next(self):
        if self.row["status"] != "RUNNING":
            return None
        remaining_total = supervisor.deadline() - awake() - supervisor.RESERVE - 8
        cap = min(SPAN_SECONDS, CASE_SECONDS-self.spent-.25, remaining_total)
        if cap < TIME_SLACK + 2:
            self.row["status"] = "HARD_CAP" if remaining_total == cap else "CASE_CAP"
        elif not self.pending:
            if self.value == self.previous:
                self.row["status"] = "NO_IMPROVEMENT"
            else:
                self.previous = self.value
                messages = ranks(self.model, self.witness)
                self.row["passes"].append([m+1 for m in messages])
                for message in messages:
                    widths = {}
                    for width in (*WIDTHS, "whole"):
                        widths.setdefault(anchor(self.case, self.witness, message, width), str(width))
                    self.pending.extend((message, start, width) for start, width in widths.items())
        if self.row["status"] != "RUNNING":
            self.snapshot()
            return None
        message, start, width = self.pending.pop(0)
        self.active = message, start
        span_name = f"{self.name}_span{len(self.seals)+1:03}"
        seed = WORK / "inputs" / f"{span_name}.json"
        write(seed, dict(witness=self.witness))
        return job(span_name, self.packet, seed, self.mode, cap, message+1, width)

    def accept(self, timing):
        self.spent += timing["elapsed_seconds"]
        self.peak = max(self.peak, rss(timing))
        assert self.spent <= CASE_SECONDS
        target = output(timing["tag"])
        if not target.exists():
            assert timing["watchdog"]
            message, start = self.active
            text = self.witness["plaintext"]
            outside = [body if i != message else body[:start] for i, body in enumerate(text)]
            write(target, dict(status="WATCHDOG_BEFORE_SNAPSHOT", message=message+1, start=start,
                               release=len(text[message])-start, outside_SHA256=text_hash(outside),
                               candidates=[], active_incumbent=None, solves=[], best_proven=False,
                               proven_ranks=0, exhausted=False, first_legal_seconds=None,
                               seconds=timing["elapsed_seconds"]))
        span = collect_span(target, timing["cap_seconds"], timing["watchdog"])
        message, start = self.active
        assert (span["message"], span["start"]) == (message+1, start)
        for cert in span["candidates"]:
            validate_witness(self.case, cert)
            self.all_candidates.setdefault(cert["text_sha256"], cert)
        best_cert = max(span["candidates"], key=lambda c: c["R2"], default=None)
        improved = best_cert is not None and best_cert["R2"] > self.value
        if improved:
            self.witness, self.value = best_cert["witness"], best_cert["R2"]
        self.row["spans"].append(dict(accepted=improved, cap=timing["cap_seconds"]))
        self.seals.append(dict(output=pin(target), timing=timing))
        self.snapshot()

    def seal(self):
        return dict(output=pin(output(self.name)), spans=self.seals, peak_bytes=self.peak)


def panel():
    supervisor.begin(2)
    protocol = published()
    if not read(OUT / "PILOT.json")["allowed"]:
        supervisor.checkpoint("STAGE2", status="STOPPED_AT_PILOT", runs={}, null=protocol["null_pool"])
        return
    runs = {}
    for mode, tags in (("TAILOPT", PILOTS), ("TAILOPT", ("EN_c", "cr_en1")), ("SHUFFLED", PILOTS)):
        cases = [Practice(tag, mode, protocol) for tag in tags]
        while True:
            batch = [(case, cfg) for case in cases if (cfg := case.next()) is not None]
            if not batch:
                break
            timings = run_jobs([cfg for _, cfg in batch])
            for case, cfg in batch:
                case.accept(timings[cfg[0]])
            write(OUTPUTS / "PANEL_LIVE.json", {case.name: case.seal() for case in cases
                                                if output(case.name).exists()})
        runs.update({case.name: case.seal() for case in cases})
        supervisor.checkpoint("PANEL_PROGRESS", status="RUNNING", runs=runs)
    supervisor.checkpoint("STAGE2", status="SEALED", runs=runs, null=protocol["null_pool"])


def main():
    configure()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["build", "check", "freeze", "pilot", "panel", "grade", "close"])
    stage = parser.parse_args().stage
    try:
        globals()[stage]()
    except Exception as error:
        supervisor.checkpoint(f"ERROR_{stage}", status="ERROR", error=repr(error))
        raise


def grade_case(name, seal, tag, protocol):
    packet, seed = item(tag, protocol)
    case, leader = parse(packet), read(seed)["witness"]
    truth = best.answer_key(case, tag)["plaintext"]
    initial = read(OUT / "STAGE0.json")["cases"][tag]
    model = Model(case)
    rows = read(CHECK(protocol["cases"][tag]["pool"]))["certificates"]
    if seal is None:
        run = dict(status="NOT_RUN", witness=leader, top20=[], spans=[], passes=[], active=None)
    else:
        run = read(CHECK(seal["output"]))
    index = initial["leader"]
    assert rows[index]["witness"] == leader
    final = run["witness"]
    final_cert = dict(witness=final, text_sha256=text_hash(final["plaintext"]))
    final_grade = validate_witness(case, final_cert, truth)
    rows[index] = final_cert
    seen = {c["text_sha256"] for c in rows}
    added = 0
    for cert in run["top20"]:
        if cert["text_sha256"] not in seen:
            validate_witness(case, cert, truth)
            rows.append(cert)
            seen.add(cert["text_sha256"])
            added += 1
    selectors, scores = select(model, rows, protocol["scoring"]["thresholds"])
    details = selector_notes(model, rows, scores, protocol["scoring"])
    chosen = selectors["C1"]
    chosen_grade = None if chosen is None else validate_witness(case, rows[chosen], truth)
    assert (chosen is not None) == (details["R2"]["passed"] or details["R0"]["passed"])
    total, spans = set(), []
    mode = "SHUFFLED" if name.startswith("shuffled") else "TAILOPT"
    bigrams = weights(case, mode)
    for i, spec in enumerate(seal["spans"] if seal else []):
        timing = spec["timing"]
        raw = collect_span(CHECK(spec["output"]), timing["cap_seconds"], timing["watchdog"])
        for cert in raw["candidates"]:
            validate_witness(case, cert, truth)
            total.add(cert["text_sha256"])
        diagnostic = match_span(raw, truth)
        if diagnostic["compatible"]:
            text = truth[raw["message"]-1]
            start = raw["start"]
            planted_score = sum(bigrams[x][y] for x, y in zip(text[start-1:-1], text[start:], strict=True))
            diagnostic["objective"] = planted_score
            diagnostic["observed_strictly_above"] = sum(c["objective"] > planted_score
                                                         for c in raw["candidates"])
            diagnostic["proven_outside_top20"] = diagnostic["observed_strictly_above"] >= TOP
            if raw["best_proven"]:
                assert planted_score <= raw["candidates"][0]["objective"]
        spans.append(span_summary(raw) | dict(planted=diagnostic, peak_bytes=rss(timing),
                     accepted=run["spans"][i]["accepted"]))
    passing = bool(chosen_grade and chosen_grade["correct"] >= LIMIT)
    reasons = []
    if not passing:
        for rule in ("R2", "R0"):
            info = details[rule]
            if rule == "R2" and info["spread"] > info["allowed"]:
                reasons.append("R2 consensus spread")
            if rule == "R0" and info["margin"] is not None and info["margin"] <= info["required_strict_margin"]:
                reasons.append("R0 score margin")
            if info["fourgram"] < info["floor"]:
                reasons.append(f"{rule} fourgram floor")
            if rule == "R0" and info["worst"] < info["worst_floor"]:
                reasons.append("R0 worst-message guard")
    error_messages = [m+1 for m, (current, target) in enumerate(zip(leader["plaintext"], truth, strict=True))
                      if current != target]
    compatible = [s for s in spans if s["planted"]["compatible"]]
    failure = None
    if not passing:
        if seal is None:
            failure = "panel stopped at pilot"
        elif final_grade["correct"] >= LIMIT or any(s["planted"]["full_text"] for s in compatible):
            failure = "selection"
        elif not any(s["message"] in error_messages for s in spans):
            failure = "wrong message targeted"
        elif any(s["planted"].get("proven_outside_top20") for s in compatible):
            failure = "bigram proxy ranks the planted tail outside 20"
        elif any(s["message"] in error_messages and s["candidates"] and not s["planted"]["compatible"]
                 for s in spans) and not compatible:
            failure = "wrong release or errors remain in the fixed exterior"
        else:
            failure = "solver budget left the planted tail's top-20 rank unresolved"
    final_r2 = model.score(final["plaintext"])
    assert run.get("final_R2", final_r2) == final_r2 >= initial["start_R2"]
    return dict(status=run["status"], start_correct=initial["start"]["correct"], final_correct=final_grade["correct"],
                start_R2=initial["start_R2"], final_R2=final_r2, baseline_C1=initial["C1"], C1=chosen_grade,
                accepted=passing, abstention_reasons=reasons if chosen is None else [],
                selector=details, failure=failure, starts=run["passes"], spans=spans, legal_tails=len(total),
                proven_optima=sum(s["best_proven"] for s in spans), objectives_proven=sum(
                    s["proven_ranks"] for s in spans), peak_bytes=None if seal is None else seal["peak_bytes"],
                repair_seconds=run.get("repair_seconds"), pool_added=added,
                incorrect_messages_at_start=error_messages)


def grade():
    supervisor.begin(3)
    protocol = published()
    panel_receipt = read(OUT / "STAGE2.json")
    assert panel_receipt["status"] in ("SEALED", "STOPPED_AT_PILOT")
    null = read(CHECK(panel_receipt["null"]))
    assert null["status"] == "UNSAT" and not null["certificates"]
    case = parse(item("EN_a", protocol)[0])
    decisions, _ = select(Model(case), null["certificates"], protocol["scoring"]["thresholds"])
    clean = decisions["C1"] is None
    panel_results, shuffled = {}, {}
    for mode, tags, results in (("tailopt", TAGS, panel_results), ("shuffled", PILOTS, shuffled)):
        for tag in tags:
            name = f"{mode}_{tag}"
            seal = panel_receipt["runs"].get(name)
            if seal is None and mode == "shuffled":
                continue
            results[tag] = grade_case(name, seal, tag, protocol)
    ran = panel_receipt["status"] == "SEALED"
    passed = sum(v["accepted"] for v in panel_results.values()) if ran else None
    return supervisor.checkpoint("STAGE3", status="HANDOFF" if passed and passed >= 3 and clean else "NO_HANDOFF",
                                 panel_ran=ran, C1_98=passed, panel=panel_results, shuffled=shuffled,
                                 null=dict(clean=clean, C1=None, saved_pool_status=null["status"],
                                           certificates=len(null["certificates"]), reason="empty certificate pool"),
                                 fresh_gate_credit=0)


def close():
    supervisor.begin("3_CLOSEOUT")
    assert read(OUT / "STAGE3.json")["status"] in ("HANDOFF", "NO_HANDOFF")
    files = [pin(path) for directory in ("inputs", "outputs", "stock")
             for path in sorted((WORK / directory).rglob("*")) if path.is_file()]
    write(OUT / "BULK_MANIFEST.json", dict(
        files=files, total_bytes=sum(p["bytes"] for p in files),
        regeneration=[
            "export TO1442_REPLAY=verify_1442 OPENBLAS_NUM_THREADS=1",
            "/Users/vycdev/eyeloop/venv/bin/python -B scripts/to1442_pins.py",
            "for stage in build check pilot panel grade close; do "
            "/Users/vycdev/eyeloop/venv/bin/python -B scripts/to1442_run.py \"$stage\" || break; done",
        ],
        prerequisites="Run from this repository with the pinned historical synthetic packets, "
                      "saved certificate pools, evaluator files and frozen tables in STAGE0/FREEZE. "
                      "The replay uses its own ignored directory. "
                      "Wall-capped solver results and timing hashes can vary with shared-machine load.",
    ))
    supervisor.checkpoint("CLOSEOUT", status="PASS", manifest=pin(OUT / "BULK_MANIFEST.json"),
                          verdict=pin(OUT / "STAGE3.json"))


if __name__ == "__main__":
    main()
