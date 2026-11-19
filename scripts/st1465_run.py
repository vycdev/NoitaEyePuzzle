"""Blind pilot and panel for the frozen STYLETRANS29 experiment."""
from pathlib import Path
import shutil
import signal
import sys

from lb1394_common import parse_packet
from st1465_grade import failure, grade, incumbent
from st1465_packets import render
from st1465_prepare import INPUTS, PROTOCOL, SCORES, STYLES
from st1465_replay import FRONTIER, outputs, terminal
from st1465_runtime import (BINARY, BLIND, GIB, GRACE, OUT, WORK, begin, can_fit, checkpoint, children,
                            committed, configure_environment, interrupt, load, native_path, pin, verify)
from st1465_trace import path_observation, trace_command

MINIMUM = 1007


def sealed_plan(verify_answers=False):
    publication = load(OUT / "INPUT_PUBLICATION.json")
    assert publication["status"] == "PUSHED"
    verify(publication["sealed"])
    seal = committed(publication["revision"], INPUTS)
    freeze = load(verify(seal["protocol"], PROTOCOL)["path"])
    assert (freeze["pilot_seconds"], freeze["panel_seconds"]) == (600, 1200)
    pins = load(verify(freeze["pins"])["path"])
    verify(pins["binary"], BINARY)
    for table in pins["tables"].values():
        verify(table)
    for row in seal["cases"].values():
        verify(row["input"])
        if verify_answers and "answer" in row:
            verify(row["answer"])
    verify(seal["scores"], SCORES)
    return seal, freeze, pins["C1"]


def case_plan(prefix, cases, name, seconds):
    case = cases[name]
    source = parse_packet(Path(verify(case["input"])["path"]))
    packet = dict(n=29, a=27, readers=[29 * x // 27 for x in range(27)],
                  language=source["language"], ciphertext=list(map(list, source["ciphertext"])),
                  crib=[[None if v == -1 else v for v in row] for row in source["crib"]])
    tag = f"{prefix}_{name}"
    assert not native_path(tag).exists(), f"Preserve prior output for {tag}"
    path = render(tag, packet, seconds, source["seed"], absolute_assets=True)
    probe = parse_packet(path)
    assert probe == dict(source, budget=seconds)
    assert path.read_text().splitlines()[-1] == "- 0 frequent"
    job = tag, [BINARY.resolve(), path.resolve(), native_path(tag).resolve(),
                f"--frontier-{FRONTIER}"], seconds
    return dict(tag=tag, name=name, record=case, packet=packet, input=pin(path), job=job)


def get_scores():
    return {row["case"]: row for name, rows in load(SCORES)["scores"].items()
            if name in STYLES for row in rows}


def native_summary(native):
    keys = ("status", "nodes", "expanded", "frontier_cap", "frontier_peak", "beam_pruned",
            "certified_completions", "distinct_texts", "scored_enqueues",
            "first_certificate_seconds", "elapsed_seconds")
    return {key: native.get(key) for key in keys} if native else None


def raw_seal(name, plans, timings):
    return checkpoint(name, status="SEALED",
                      cases={p["name"]: dict(tag=p["tag"], input=p["input"], timing=timings[p["tag"]],
                                             outputs=outputs(p["tag"])) for p in plans})


def blind_grades(plans, timings, seconds, rule):
    rows = {}
    for p in plans:
        tag = p["tag"]
        timing = timings[tag]
        native = terminal(tag, timing)
        selected = grade(tag, p["packet"], None, seconds, native, rule) if native else None
        rows[p["name"]] = dict(tag=tag, timing=timing, native=native_summary(native),
                               selection=selected)
    return rows


def pilot(seal, freeze, rule):
    begin("STAGE2")
    seconds = freeze["pilot_seconds"]
    cases = seal["cases"]
    planned = [case_plan("pilot", cases, row["case"], seconds) for row in freeze["plants"]
               if row["index"] == 0 and row["case"] in cases]
    timings = children([p["job"] for p in planned], cwd=BLIND) if planned else {}
    raw_seal("PILOT_SEAL", planned, timings)
    rows = blind_grades(planned, timings, seconds, rule)
    scores = get_scores()
    for p in planned:
        name = p["name"]
        score = scores[name]
        info = rows[name]
        picked = info["selection"] and info["selection"]["C1"]
        info.update(planted_score=score, comparison=incumbent(p["tag"], seconds, score) if info["native"] else None,
                    C1_exact=bool(picked and picked["text_sha256"] == score["text_sha256"]))
    checkpoint("PILOT_C1", status="SEALED", rows=rows)
    has_certificate = any((r["comparison"] or {}).get("top") for r in rows.values())
    diagnostic = {}
    if not has_certificate:
        observe = [p for p in planned if (rows[p["name"]]["native"] or {}).get("scored_enqueues", 0)]
        if observe and can_fit(seconds + GRACE):
            build = freeze["blind_trace"]
            verify(build["binary"])
            jobs = [trace_command(f"ancestry_{p['tag']}", p["tag"]) for p in observe]
            checks = children(jobs, cwd=BLIND)
            checkpoint("ANCESTRY_SEAL", status="SEALED", cases={
                tag: dict(timing=checks[tag], outputs=outputs(tag)
                          + ([pin(path)] if (path := native_path(tag, ".ancestry.tsv")).exists() else []))
                for tag, *_ in jobs})
            for p, (tag, _, _) in zip(observe, jobs, strict=True):
                truth = load(verify(p["record"]["answer"])["path"])
                diagnostic[p["name"]] = path_observation(p["tag"], tag, p["packet"], truth)
        elif observe:
            diagnostic = {p["name"]: dict(status="SKIPPED_TIME_LIMIT") for p in observe}
    first_suffix = any(row.get("first_scored") for row in diagnostic.values())
    trigger = "legal certificate" if has_certificate else "first scored planted suffix" if first_suffix else None
    run_styles = list(freeze["available_styles"]) if trigger else [
        style for style in freeze["available_styles"] if style == "G-EN"]
    return checkpoint("STAGE2", status="PANEL" if run_styles else "STOP_NO_AVAILABLE_PANEL_STYLE",
                      trigger=trigger, rows=rows, ancestry=diagnostic, panel_styles=run_styles,
                      blocked_sources=[style for style in STYLES if style not in freeze["available_styles"]])


def panel(seal, freeze, rule, pilot_result):
    begin("STAGE3")
    cases, seconds = seal["cases"], freeze["panel_seconds"]
    styles = pilot_result["panel_styles"]
    ordered = [row["case"] for row in (*freeze["nulls"], *freeze["plants"])
               if row["style"] in styles and row["case"] in cases]
    plans, timings, dropped = [], {}, {}
    while ordered:
        if not can_fit(seconds + GRACE + 10) or shutil.disk_usage(WORK).free < 6 * GIB:
            reason = "disk below 6 GiB" if shutil.disk_usage(WORK).free < 6 * GIB else "hard awake limit"
            dropped = dict.fromkeys(ordered, reason)
            break
        batch, ordered = ordered[:2], ordered[2:]
        pack = [case_plan("panel", cases, name, seconds) for name in batch]
        group = children([p["job"] for p in pack], cwd=BLIND)
        timings.update(group)
        plans += pack
        raw_seal(f"PANEL_BATCH_{len(plans)}", pack, group)
    raw_seal("PANEL_SEAL", plans, timings)
    blind = blind_grades(plans, timings, seconds, rule)
    checkpoint("PANEL_C1_SEAL", status="SEALED", rows=blind)
    scores = get_scores()
    rows = {}
    for p in plans:
        name, tag, record = p["name"], p["tag"], p["record"]
        blind_row = blind[name]
        native = terminal(tag, timings[tag])
        info = dict(blind_row, style=record["style"], passed=False)
        if not native:
            info["failure"] = "watchdog or child error"
        elif "answer" not in record:
            info.update(null_abstains=blind_row["selection"]["C1"] is None,
                        null_has_readable_certificate=bool(blind_row["selection"]["readable"]))
        else:
            truth = load(verify(record["answer"])["path"])
            selected = grade(tag, p["packet"], truth, seconds, native, rule)
            assert ((selected["C1"] or {}).get("text_sha256")
                    == (blind_row["selection"]["C1"] or {}).get("text_sha256"))
            assert selected["C1_source"] == blind_row["selection"]["C1_source"]
            picked = selected["C1"]
            passed = bool(picked and picked["correct"] >= MINIMUM and picked["reencrypted_messages"] == 9)
            comparison = incumbent(tag, seconds, scores[name])
            info.update(passed=passed, selection=selected, comparison=comparison, planted_score=scores[name],
                        failure=None if passed else failure(selected, comparison, scores[name]))
        rows[name] = info
    totals = {}
    for style, lang in STYLES.items():
        available = style in freeze["available_styles"]
        plants = [row for case, row in rows.items() if case.startswith(lang)]
        null = rows.get(f"null_{lang}")
        passing = sum(row["passed"] for row in plants)
        null_abstained = null and null.get("null_abstains")
        null_readable = null and null.get("null_has_readable_certificate")
        assessed = sum(row["native"] is not None for row in plants)
        verdict = ("SOURCE_BLOCKED" if not available else "PILOT_RULE_SKIPPED" if style not in styles
                   else "INCOMPLETE" if assessed != 4 or null_abstained is None
                   else "PASS" if passing >= 3 and null_abstained else "FAIL")
        totals[style] = dict(verdict=verdict, evaluated=assessed, passed=passing,
                             null_abstained=null_abstained, null_readable=null_readable)
    return checkpoint("STAGE3", status="COMPLETE" if not dropped else "RESOURCE_LIMIT",
                      rows=rows, styles=totals, dropped=dropped)


def main():
    configure_environment()
    assert not (OUT / "STAGE3.json").exists(), "Preserve the existing panel"
    seal, freeze, rule = sealed_plan()
    pilot_result = load(OUT / "STAGE2.json") if (OUT / "STAGE2.json").exists() else pilot(seal, freeze, rule)
    panel(seal, freeze, rule, pilot_result)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGHUP, interrupt)
    if sys.argv[1:] != ["run"]:
        raise SystemExit("Use run after the sealed input commit")
    try:
        main()
    except (Exception, KeyboardInterrupt) as exc:
        for stage in ("STAGE2", "STAGE3"):
            if not (OUT / f"{stage}.json").exists():
                checkpoint(stage, status="FAIL", reason=f"{type(exc).__name__}: {exc}")
                break
        raise
