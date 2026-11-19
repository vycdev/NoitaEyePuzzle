"""Run the frozen pilot and panel, seal decisions, then regenerate the practice answers."""
from pathlib import Path
import signal

from se1468_grade import FLOOR, grade, planted_scores
from se1468_packets import render, replay
from se1468_prepare import CASES, NULL, PROTOCOL, SCORES, SEAL, answer_commitment, make_plant, model_and_body, paths
from se1468_replay import FRONTIER, outputs, packet_from, terminal
from se1468_runtime import (BINARY, BLIND, GIB, GRACE, OUT, WORK, begin, can_fit, checkpoint, children,
                            committed, git, interrupt, load, native_path, pin, publish, verify)
from se1468_selector import MINIMUM, c1s, load_live, result, summarize
from se1468_trace import build, path_observation, trace_command


def assets_and_plan():
    ref = load(OUT / "STAGE3_FREEZE.json")
    assert ref["status"] == "PUSHED"
    revision = ref["revision"]
    plan = committed(revision, PROTOCOL)
    sealed = committed(revision, SEAL)
    selector = committed(revision, OUT / "STAGE2.json")
    verify(sealed["protocol"])
    verify(sealed["scores"])
    assert selector["status"] in {"FROZEN_CANDIDATE", "NO_RULE"}
    for name in ("selector", "grader", "replay"):
        verify(ref[name])
    pins = load(verify(plan["pins"])["path"])
    for file in [pins["binary"], pins["source"], *pins["tables"].values(), *pins["extra_code"]]:
        verify(file)
    return plan, sealed, pins["C1"], selector["config"], pins


def freeze_for_search():
    assert not (OUT / "STAGE3_START.json").exists()
    assert not any((WORK / "outputs").glob("pilot_*"))
    revision = publish("Freeze STYLEEN29 selector and seal English practice packets", paths())
    return checkpoint("STAGE3_FREEZE", status="PUSHED", revision=revision,
                      selector=pin("scripts/se1468_selector.py"), grader=pin("scripts/se1468_grade.py"),
                      replay=pin("scripts/se1468_run.py"),
                      dev_checks=pin(OUT / "STAGE2.json"), packets=pin(SEAL))


def plan_case(prefix, case, seconds, sealed):
    base_pkt = Path(verify(sealed["cases"][case]["input"])["path"])
    packet, original = packet_from(base_pkt)
    tag = f"{prefix}_{case}"
    assert not native_path(tag).exists(), f"Preserve existing {tag} raw output"
    rendered = render(tag, packet, seconds, original["seed"], absolute_assets=True)
    runtime_packet, runtime = packet_from(rendered)
    assert runtime_packet == packet and runtime == dict(original, budget=seconds)
    assert rendered.read_text().splitlines()[-1] == "- 0 frequent"
    job = (tag, [BINARY.resolve(), rendered.resolve(), native_path(tag).resolve(),
                 f"--frontier-{FRONTIER}"], seconds)
    return dict(case=case, tag=tag, packet=packet, seconds=seconds, input=pin(rendered), job=job)


def run(planned, name):
    timings = children([r["job"] for r in planned], cwd=BLIND) if planned else {}
    checkpoint(name, status="SEALED", cases={
        p["case"]: dict(tag=p["tag"], input=p["input"], timing=timings[p["tag"]],
                        outputs=outputs(p["tag"])) for p in planned})
    return timings


def native_summary(native):
    keys = ("status", "nodes", "expanded", "frontier_cap", "frontier_peak", "beam_pruned",
            "certified_completions", "distinct_texts", "scored_enqueues",
            "first_certificate_seconds", "elapsed_seconds")
    return {k: native[k] for k in keys if k in native}


def blind_picks(planned, timings, c1, config):
    scores = {}
    for p in planned:
        tag, packet, seconds = p["tag"], p["packet"], p["seconds"]
        timing = timings[tag]
        native = terminal(tag, timing)
        if native is None:
            scores[p["case"]] = dict(timing=timing, native=None, status="CHILD_FAILED")
            continue
        ranked, buffers = load_live(tag, packet, seconds)
        pool = summarize(packet, ranked, buffers, c1)
        legacy = grade(tag, packet, None, seconds, native, c1)
        assert pool["certificates"] == legacy["eligible_distinct"]
        assert pool["floor_certificates"] == legacy["readable"]
        assert pool["C1_source"] == legacy["C1_source"]
        assert result(pool["C1"], ranked, buffers, None) == legacy["C1"]
        choice, route = c1s(pool, config)
        scores[p["case"]] = dict(timing=timing, native=native_summary(native), status="GRADED",
                                 pool=pool, C1=pool["C1"], C1_S=choice, C1_S_source=route)
    return scores


def truth_for(plan, p, sealed):
    model, body, source_id = model_and_body(plan)
    plant = next(item for item in plan["cases"] if item["case"] == p["case"])
    packet, truth = make_plant(model, body, source_id, plant)
    assert packet == p["packet"]
    assert answer_commitment(truth) == sealed["cases"][p["case"]]["answer_commitment"]
    return truth


def miss_class(picked, planted, ranked):
    if picked and picked["correct"] >= MINIMUM:
        return None
    top = ranked[0] if ranked else None
    if planted["old4"] < FLOOR:
        return "model-limited: planted order-four suffix score below floor"
    if top and top["S"] > planted["S"] + 1e-10:
        return "model-limited: wrong legal filling has higher S"
    if top and top["text_sha256"] == planted["text_sha256"]:
        return "selection-limited: exact text ranked first and was declined or passed over"
    if not any(row["text_sha256"] == planted["text_sha256"] for row in ranked):
        return "search-limited: planted filling absent within the frozen cap"
    return "selection-limited: exact filling lost the search order tie-break"


def reveal(planned, selected, plan, sealed, config):
    scores = load(SCORES)["scores"][plan["source_label"]]
    rows = {}
    for p in planned:
        case = p["case"]
        row = selected[case]
        rows[case] = row.copy()
        if row["native"] is None:
            continue
        ranked, buffers = load_live(p["tag"], p["packet"], p["seconds"])
        if case == NULL:
            rows[case].update(null_C1_clean=row["C1"] is None, null_C1_S_clean=row["C1_S"] is None)
            continue
        truth = truth_for(plan, p, sealed)
        decoded = replay(p["packet"], truth)
        planted = planted_scores(p["packet"], truth)
        assert planted == next({k: v for k, v in x.items() if k != "case"} for x in scores if x["case"] == case)
        best = ranked[0] if ranked else None
        c1 = result(row["C1"], ranked, buffers, decoded)
        candidate = result(row["C1_S"], ranked, buffers, decoded)
        rows[case].update(planted=planted, exact_rank=next(
            (i + 1 for i, r in enumerate(ranked) if r["text_sha256"] == planted["text_sha256"]), None),
            top=result(best, ranked, buffers, decoded), planted_key_reencrypted_messages=9,
            C1=c1, C1_S=candidate, C1_miss=miss_class(c1, planted, ranked),
            C1_S_miss=miss_class(candidate, planted, ranked) if config else None)
    return rows


def pilot(plan, sealed, c1, config, pins):
    begin("PILOT")
    p = plan_case("pilot", "en0", plan["pilot_seconds"], sealed)
    timings = run([p], "PILOT_RAW_SEAL")
    decisions = blind_picks([p], timings, c1, config)
    checkpoint("PILOT_DECISION_SEAL", status="SEALED", rows=decisions)
    picked = decisions["en0"]
    certificates = (picked.get("pool") or {}).get("certificates", 0)
    trace = None
    if not certificates and (picked.get("native") or {}).get("scored_enqueues") and can_fit(1900):
        tracker = build(pins["source"])
        job = trace_command("pilot_ancestry", p["tag"])
        trace_timings = children([job], cwd=BLIND)
        checkpoint("PILOT_TRACE_SEAL", status="SEALED", build=tracker, timings=trace_timings,
                   outputs=outputs(job[0]))
        if terminal(job[0], trace_timings[job[0]]):
            trace = path_observation(p["tag"], job[0], p["packet"], truth_for(plan, p, sealed))
        else:
            trace = dict(status="DIAGNOSTIC_CHILD_FAILED")
    rows = reveal([p], decisions, plan, sealed, config)
    full = bool(certificates or (trace and trace.get("first_scored")))
    checkpoint("PILOT", status="FULL_PANEL" if full else "TWO_PLANTS_PLUS_NULL",
               any_certificate=bool(certificates), ancestry=trace, rows=rows)
    return full


def choose_panel(full, seconds):
    groups = [list(CASES[2:]), list(CASES[:2]), [NULL]] if full else [list(CASES[:2]), [NULL]]
    if not can_fit(sum(1 for group in groups if group) * (seconds + GRACE)):
        while groups and not can_fit(len(groups) * (seconds + GRACE)):
            groups.pop()
    return groups


def panel(plan, sealed, c1, config, full):
    begin("PANEL")
    seconds = plan["panel_seconds"]
    groups = choose_panel(full, seconds)
    selected_cases = [name for batch in groups for name in batch]
    planned = [plan_case("panel", case, seconds, sealed) for case in selected_cases]
    timings = run(planned, "PANEL_RAW_SEAL")
    decisions = blind_picks(planned, timings, c1, config)
    checkpoint("PANEL_DECISION_SEAL", status="SEALED", rows=decisions)
    rows = reveal(planned, decisions, plan, sealed, config)
    attempted = set(selected_cases)
    target = set(CASES if full else CASES[:2]) | {NULL}
    null = rows.get(NULL, {})
    counts = {}
    for grader, enabled in (("C1", True), ("C1_S", bool(config))):
        if not enabled:
            continue
        picks = [rows[case].get(grader) for case in CASES if case in rows]
        qualifying = sum(bool(pick and pick["correct"] >= MINIMUM and pick["reencrypted_messages"] == 9)
                         for pick in picks)
        counts[grader] = dict(exact=sum(bool(pick and pick["correct"] == 1027) for pick in picks),
                              qualifying=qualifying, wrong=sum(bool(pick and pick["correct"] < MINIMUM)
                                                               for pick in picks),
                              clean_null=null.get(f"null_{grader}_clean"),
                              passes_all_four=(qualifying >= 3 and null.get(f"null_{grader}_clean") is True
                                               and all(rows.get(case, {}).get("native") for case in CASES)),
                              misses={case: rows[case].get(f"{grader}_miss")
                                      for case in CASES if case in rows and rows[case].get(f"{grader}_miss")})
    checkpoint("STAGE3", status="COMPLETE" if attempted == target and all(r["native"] for r in rows.values())
               else "PARTIAL", panel_scope="four plants and null" if full else "two plants and null",
               dropped=sorted(target - attempted), pilot=pin(OUT / "PILOT.json"), rows=rows, grades=counts)


def stage3():
    if not (OUT / "STAGE3_FREEZE.json").exists():
        freeze_for_search()
    begin("STAGE3")
    plan, seal, c1, config, pins = assets_and_plan()
    full = pilot(plan, seal, c1, config, pins)
    panel(plan, seal, c1, config, full)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGHUP, interrupt)
    stage3()
