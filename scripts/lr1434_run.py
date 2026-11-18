"""Run and grade the bounded CERTREPAIR synthetic practice panel."""
from itertools import groupby
from pathlib import Path
import subprocess
import sys

import cn1420_run as supervisor
from sc1409_replay_io import parse, pin, read, text_hash, write

WORK = Path("generated/lr1434")
OUT = Path("results/certrepair_1434_20261118")
PRIOR = Path("results/clauseguide_1426_20261118")
ENGINE = WORK / "stock/cg1426_pool.py"
ENGINE_SOURCE = Path("scripts/cg1426_pool.py")
FROZEN = "cd3353196"
REPORTED = "968a2bedd"
SLOTS = {
    "EN_a": ("MAIN_EN_A_SEALED", "main_EN_a_EN_a_P", 400),
    "cr_fi0": ("REPLAY_MAIN_SEALED", "replay_main_cr_fi0_P", 21),
    "EN_c": ("CONFIRM_SEALED", "confirm_EN_c_P", 44),
    "cr_en1": ("CONFIRM_SEALED", "confirm_cr_en1_P", 12),
}
NEED = supervisor.need
CHECK = supervisor.checked

supervisor.WORK = WORK
supervisor.OUT = OUT


def git_blob(revision, path):
    return subprocess.check_output(["git", "show", f"{revision}:{path}"], timeout=30)


def historical(path, revision):
    NEED(path.read_bytes() == git_blob(revision, path), f"historical receipt differs: {path}")
    return read(path)


def checked_prior():
    prior = historical(PRIOR / "FREEZE.json", FROZEN)
    for item in prior["sources"] + prior["scoring"]["assets"]:
        CHECK(item)
    for name in ("r2", "guard"):
        CHECK(prior["scoring"][name])
    for tag in (*SLOTS, "gate_null"):
        for field in ("solver_input", "root"):
            CHECK(prior["cases"][tag][field])
    for item in (prior["selector_spec"], prior["prior_freeze"]):
        CHECK(item)
    return prior


def load_pools():
    pools = {}
    for tag, (seal_name, run, count) in SLOTS.items():
        seal_path = PRIOR / f"{seal_name}.json"
        seal = historical(seal_path, REPORTED)["rows"][run]
        path = CHECK(seal["output"])
        records = read(path)["certificates"]
        NEED(len(records) == count, f"{tag}: pool size differs")
        pools[tag] = dict(path=path, records=records, seal=seal_path,
                          saved_peak_bytes=seal["timing"]["peak_rss_bytes"])
    return pools


def answer(case, spec):
    from cn1420_stages import answer_for

    item = spec["answer"]
    path = Path(item["path"])
    local = Path("generated/cr1413/answers") / path.name
    if path.is_absolute() and local.is_file():
        path = local
    return answer_for(spec | {"answer": item | {"path": str(path)}}, case)[0]


def stage0():
    supervisor.begin(0)
    prior = checked_prior()
    from importlib.metadata import version
    observed = dict(python=sys.version.split()[0], pysat=version("python-sat"), numpy=version("numpy"))
    NEED(observed == prior["versions"], f"versions differ: {observed}")
    source = next(item for item in prior["sources"] if item["path"] == str(ENGINE_SOURCE))
    ENGINE.write_bytes(git_blob(FROZEN, ENGINE_SOURCE))
    CHECK(source, ENGINE)
    compile(ENGINE.read_bytes(), str(ENGINE), "exec")
    pools = load_pools()
    spec = prior["cases"]["EN_a"]
    packet, root = CHECK(spec["solver_input"]), CHECK(spec["root"])
    tag = "prefix_EN_a"
    timing = supervisor.child(*supervisor.sat_job(tag, ENGINE, packet, root, 1800, 8, "adaptive"))
    path = WORK / "outputs/prefix_EN_a.json"
    replay = read(path)
    NEED(replay["status"] == "TEXT_LIMIT", "fixed prefix replay capped")
    from cn1420_stages import validate_witness
    expected = [r["text_sha256"] for r in pools["EN_a"]["records"][:8]]
    case = parse(packet)
    truth = answer(case, spec)
    actual = [validate_witness(case, row, truth) for row in replay["certificates"]]
    NEED([r["text_sha256"] for r in actual] == expected and actual[0]["correct"] == 966,
         "frozen EN_a prefix does not match")
    supervisor.checkpoint("STAGE0_PINS", status="PASS", engine=pin(ENGINE), versions=observed,
                          pools={tag: dict(output=pin(p["path"]), seal=pin(p["seal"]),
                                          texts=len(p["records"])) for tag, p in pools.items()},
                          prefix=actual, timing=timing, output=pin(path))


def scores_and_order(case, records, prior):
    from lr1434_score import Model, select

    model = Model(case)
    choices, scores = select(model, records, prior["scoring"]["thresholds"])
    order = sorted(range(len(scores)), key=lambda i: (-scores[i]["S"], i))
    return model, choices, scores, order


def differences(left, right):
    rows = []
    offset = 0
    for message, (a, b) in enumerate(zip(left, right, strict=True), 1):
        positions = [i for i, (x, y) in enumerate(zip(a, b, strict=True), 1) if x != y]
        if positions:
            runs = [list(group) for _, group in groupby(enumerate(positions), lambda pair: pair[1]-pair[0])]
            rows.append(dict(message=message, positions=positions,
                             flat_positions=[offset+i for i in positions],
                             runs=[dict(start=run[0][1], length=len(run)) for run in runs]))
        offset += len(a)
    return rows


def diagnose0():
    from cn1420_stages import validate_witness
    from lr1434_score import RULES

    NEED(read(OUT / "STAGE0_PINS.json")["status"] == "PASS", "prefix replay failed")
    prior = checked_prior()
    assessments = {}
    expected = {"EN_a": (1001, None, None, None), "cr_fi0": (1005, None, None, None),
                "EN_c": (1025, 1025, 1025, None), "cr_en1": (1027, 1027, None, 1027)}
    for tag, pool in load_pools().items():
        spec = prior["cases"][tag]
        case = parse(CHECK(spec["solver_input"]))
        truth = answer(case, spec)
        records = pool["records"]
        grades = [validate_witness(case, row, truth) for row in records]
        model, choose, scores, order = scores_and_order(case, records, prior)
        index = order[0]
        start = grades[index]
        returned = {rule: grades[choose[rule]]["correct"] if choose[rule] is not None else None
                    for rule in RULES}
        NEED((start["correct"], *(returned[name] for name in RULES)) == expected[tag],
             f"{tag}: initial rank or selector differs")
        seed = WORK / "inputs" / f"{tag}_seed.json"
        write(seed, {"witness": records[index]["witness"]})
        entry = dict(start=start, decisions=returned, saved_pool=pin(pool["path"]),
                     seed=pin(seed), pool=len(records), start_R2=scores[index]["S"],
                     saved_peak_bytes=pool["saved_peak_bytes"])
        if tag in ("EN_a", "cr_fi0"):
            entry.update(differences=differences(records[index]["witness"]["plaintext"], truth),
                         planted_R2=model.score(truth),
                         planted_minus_start_R2=model.score(truth)-scores[index]["S"])
        assessments[tag] = entry
    supervisor.checkpoint("STAGE0", status="PASS", diagnosis_only=True,
                          pins=pin(OUT / "STAGE0_PINS.json"), cases=assessments)


def timed_job(tag, script, args, cap):
    invoked = supervisor.awake()
    return tag, [supervisor.PYTHON, "-B", Path("scripts") / script, *args,
                 f"{invoked+cap-1.2:.9f}"], cap


def stage1():
    supervisor.begin(1)
    stage0 = read(OUT / "STAGE0.json")
    NEED(stage0["status"] == "PASS", "stage 0 must pass")
    prior = checked_prior()
    toy_receipt = read(CHECK(prior["stage1"]))["toys"]
    jobs = []
    for label in ("full", "short"):
        control = toy_receipt[label]
        output = WORK / "outputs" / f"toy_{label}.json"
        jobs.append(timed_job(f"toy_{label}", "lr1434_toys.py",
                              [CHECK(control["input"]), CHECK(control["root"]), output], 120))
    timings = supervisor.children(jobs)
    report = {}
    for tag, _, _ in jobs:
        timing = timings[tag]
        NEED(timing["returncode"] == 0 and timing["watchdog"] is None, f"{tag} failed: {timing}")
        path = WORK / "outputs" / f"{tag}.json"
        result = read(path)
        report[tag] = {k: v for k, v in result.items() if k != "queries"} | {
            "output": pin(path), "timing": timing, "checks": len(result["queries"])}
    return supervisor.checkpoint("STAGE1", status="PASS", toy_checks=report,
                                 adapter_retry="Corrected the toy oracle to use the supplied identity move and the 1409 planted key.")


def freeze():
    from lr1434_repair import CENTERS, FILLINGS, GROUPS, RADII, SEED_RANDOM, WINDOW_SECONDS
    from lr1434_score import RULES

    prior = checked_prior()
    stage0 = read(OUT / "STAGE0.json")
    stage1 = read(OUT / "STAGE1.json")
    NEED(stage0["status"] == stage1["status"] == "PASS", "development checks required")
    source = read(CHECK(prior["prior_freeze"]))["stage1"]
    lineage = read(CHECK(source))["practice_inputs"]["gate_null"]
    CHECK(lineage)
    pool_cases = {}
    for tag, item in stage0["cases"].items():
        spec = prior["cases"][tag]
        pool_cases[tag] = {k: spec[k] for k in ("solver_input", "root", "language", "known")} | {
            "first_incumbent": item["seed"], "pool": item["saved_pool"]}
    null = prior["cases"]["gate_null"]
    null_case = {k: null[k] for k in ("solver_input", "root", "language", "known")}
    paths = [Path("scripts") / f"lr1434_{suffix}.py"
             for suffix in ("run", "score", "repair", "toys")]
    return supervisor.checkpoint(
        "FREEZE", status="FROZEN_REUSED_SYNTHETIC_PANEL", step=1434,
        source_freeze=pin(PRIOR / "FREEZE.json"), source_freeze_commit=FROZEN,
        source_report_commit=REPORTED, versions=prior["versions"], engine_copy=pin(ENGINE),
        source_files=[*(pin(path) for path in paths), *prior["sources"]],
        stage0=pin(OUT / "STAGE0.json"), stage1=pin(OUT / "STAGE1.json"),
        cases=pool_cases, null=null_case, null_lineage=lineage, scoring=prior["scoring"],
        full_gate_credit=0, synthetic_only=True,
        framing="29 cards, L1249, all nine messages, 3/8 known as prefixes, readers supplied",
        start="Stable highest mean hidden-letter R2 five-gram score from the saved legal pool.",
        schedule=dict(centers=CENTERS, groups_per_radius=GROUPS, radii=RADII,
                      window_cap_seconds=WINDOW_SECONDS, alternate_filling_limit=FILLINGS,
                      priority="Ascending conditional five-gram log probability, then message and in-message position. Recompute at the start of each radius.",
                      random="Uniformly shuffle hidden positions without replacement at each radius.",
                      seed=SEED_RANDOM, scope="Neighbours on the same message. A shared emission is free only if all its occurrences are open and hidden.",
                      solver="Frozen adaptive P prefix and configured CaDiCaL, shared incremental emission choices and exact repeated-glyph path implications. Assume fixed emissions; key stays free. Warm phases from the current legal key. Text blocks are scoped to each window.",
                      accept="Keep the best verified strict R2-score improvement among legal distinct fillings before the window budget. Do not restart until all groups and radii in the sweep finish.",
                      stop="First full sweep without strict improvement or case cap."),
        selector=dict(names=RULES,
                      pool="Replace the original R2-score leader with the final repair at its original encounter index. Retain all other original candidates, and no intermediate repair texts.",
                      rule="R2, else guarded R0. An unchanged seed preserves the original decision.",
                      min_correct=1007, total=1027,
                      budgeted_repairs="A reaped watchdog stop may use only a complete certified snapshot within time and memory budgets.",
                      confirmation="EN_c and en1 count as successes only when C1 accuracy is at least their saved baseline.",
                      handoff="At least three C1 returns with >=1007/1027 and legal re-encryption of all nine messages, plus an evaluable clean null. Handoff is for a fresh sealed gate only.",
                      null_rule="C1, R2 and guarded R0 all abstain and no retained legal certificate meets the old4 readability floor. A failed or unassessable null cannot authorize a handoff."),
        budget=dict(awake_seconds=14400, prior_pool_seconds=1800, repair_seconds=1200,
                    panel_seconds_per_plant=3000, null_p_seconds=1200, null_repair_seconds_if_found=1200,
                    disk_min_bytes=6*supervisor.GIB, watchdog_bytes=4*supervisor.GIB,
                    simultaneous_children=2, drop_order=["RANDOM cr_fi0", "RANDOM EN_a"]))


def published():
    path = OUT / "FREEZE.json"
    protocol = historical(path, "origin/main")
    for key in ("stage0", "stage1", "source_freeze", "engine_copy", "null_lineage"):
        CHECK(protocol[key])
    for item in protocol["source_files"] + protocol["scoring"]["assets"]:
        CHECK(item)
    for key in ("solver_input", "root"):
        CHECK(protocol["null"][key])
    for key in ("r2", "guard"):
        CHECK(protocol["scoring"][key])
    for tag, spec in protocol["cases"].items():
        for field in ("solver_input", "root", "first_incumbent", "pool"):
            CHECK(spec[field])
    return protocol


def repair_job(tag, spec, mode):
    packet, root, seed = [CHECK(spec[name]) for name in ("solver_input", "root", "first_incumbent")]
    return timed_job(tag, "lr1434_repair.py",
                     [packet, root, seed, mode, WORK / "outputs" / f"{tag}.json"], 1200)


def output_record(timing):
    name = timing["tag"]
    output = WORK / "outputs" / f"{name}.json"
    pin_out = pin(output) if output.exists() else None
    return dict(timing=timing, output=pin_out)


def null_repair_spec(protocol, null_run):
    from cn1420_stages import validate_witness

    if not null_run["output"]:
        return None
    spec = protocol["null"]
    case = parse(CHECK(spec["solver_input"]))
    records = read(CHECK(null_run["output"]))["certificates"]
    for row in records:
        validate_witness(case, row)
    if not records:
        return None
    _, _, _, order = scores_and_order(case, records, protocol)
    seed = WORK / "inputs/null_seed.json"
    write(seed, {"witness": records[order[0]]["witness"]})
    return spec | {"first_incumbent": pin(seed)}


def stage2():
    supervisor.begin(2)
    protocol = published()
    specs = protocol["cases"]
    null = protocol["null"]
    rows = {}
    dropped = []

    def batch(*jobs):
        timings = supervisor.children(jobs)
        rows.update({k: output_record(v) for k, v in timings.items()})
        supervisor.checkpoint("PANEL_CHECKPOINT", status="RUNNING", runs=rows, dropped=dropped)

    def run(tag, case, mode="REPAIR"):
        return repair_job(tag, specs[case], mode)

    batch(run("repair_EN_a", "EN_a"),
          supervisor.sat_job("pool_null", ENGINE, CHECK(null["solver_input"]),
                             CHECK(null["root"]), 1200, 400, "adaptive"))
    batch(run("repair_fi0", "cr_fi0"), run("repair_EN_c", "EN_c"))
    null_spec = null_repair_spec(protocol, rows["pool_null"])
    if null_spec:
        batch(run("repair_en1", "cr_en1"), repair_job("repair_null", null_spec, "REPAIR"))
    else:
        batch(run("repair_en1", "cr_en1"))

    available = supervisor.deadline() - supervisor.awake() - supervisor.RESERVE
    if available > 1206:
        # Preserve both unless time can accommodate only the primary control.
        jobs = [run("random_EN_a", "EN_a", "RANDOM")]
        if available > 1210:
            jobs.append(run("random_fi0", "cr_fi0", "RANDOM"))
        else:
            dropped.append("random_fi0")
        batch(*jobs)
    else:
        dropped.extend(("random_fi0", "random_EN_a"))
    supervisor.checkpoint("STAGE2", status="SEALED_SYNTHETIC_OUTPUTS", runs=rows, dropped=dropped)


def benchmark_grade(case, key, truth):
    from sc1409_replay_io import grade

    row = grade(case, key, truth)
    NEED(row["reencrypted"] == len(case.ciphertext), "physical replay incomplete")
    return row


def grades_for_selection(model, records, truth, case, protocol):
    from lr1434_score import FLOOR, RULES, select

    indices, scores = select(model, records, protocol["scoring"]["thresholds"])
    result = {}
    for rule in RULES:
        i = indices[rule]
        result[rule] = (None if i is None else scores[i] | dict(rank=i+1)
                        | benchmark_grade(case, records[i]["witness"], truth))
    return result, sum(row["old4"] >= FLOOR for row in scores)


def certified_final(raw, seed, case):
    """Select the last complete repair and any strictly better legal in-flight finding."""
    from lr1434_score import Model

    model = Model(case)
    start_key = seed["witness"]
    start_S = model.score(start_key["plaintext"])
    key, score = start_key, start_S
    accepted = []
    if not raw:
        return key, start_S, accepted
    NEED(raw["start_sha256"] == text_hash(key["plaintext"]) and raw["start_S"] == start_S,
         "panel seed or language score differs")
    snapshot = list(raw["accepted"])
    if raw.get("active") and raw["active"].get("best_witness"):
        active = raw["active"]
        snapshot.append(dict(window=len(raw["windows"])+1, witness=active["best_witness"],
                             S=active["best_S"], witness_peak_bytes=active["best_witness_peak_bytes"]))
    for row in snapshot:
        checked = benchmark_grade(case, row["witness"], None)
        new_score = model.score(row["witness"]["plaintext"])
        NEED(start_S < new_score == row["S"], "a repair did not improve the score")
        if row["witness_peak_bytes"] < 4*supervisor.GIB:
            NEED(new_score > score, "accepted repairs do not improve monotonically")
            key, score = row["witness"], new_score
            accepted.append(dict(window=row["window"], S=score, **checked))
    return key, start_S, accepted


def coverage(initial, final, truth, raw):
    if truth is None or raw is None:
        return None
    wrong = {(m, i) for m, (body, expected) in enumerate(zip(initial, truth, strict=True))
             for i, (x, y) in enumerate(zip(body, expected, strict=True)) if x != y}
    windows = raw["windows"][:]
    if raw["active"]:
        windows.append(raw["active"])
    opened = [set(map(tuple, w.get("released", []))) for w in windows]
    touched = wrong & set().union(*opened)
    missing = [[m+1, i+1] for m, i in sorted(wrong-touched)]
    corrected = sum(final[m][i] == truth[m][i] for m, i in wrong)
    return dict(wrong=len(wrong), ever_released=len(touched),
                maximum_wrong_released_in_one=max((len(wrong & opened_set) for opened_set in opened), default=0),
                never_released=missing, corrected=corrected)


def memory(timing):
    return max(timing["peak_rss_bytes"], timing["sampled_rss_bytes"])


def repair_grade(tag, case_id, run, prior, protocol):
    from lr1434_score import Model

    case_spec = protocol["cases"][case_id]
    case = parse(CHECK(case_spec["solver_input"]))
    records = read(CHECK(case_spec["pool"]))["certificates"]
    model = Model(case)
    seed = read(CHECK(case_spec["first_incumbent"]))
    truth = answer(case, prior["cases"][case_id])
    raw = read(CHECK(run["output"])) if run["output"] else None
    timing = run["timing"]
    usable_stop = timing["reaped"] and (timing["returncode"] == 0 or timing["watchdog"] in {"memory", "time"})
    key, start_S, accepted = certified_final(raw if usable_stop else None, seed, case)
    start_key = seed["witness"]
    start = benchmark_grade(case, start_key, truth)
    final = benchmark_grade(case, key, truth)
    idx = next(i for i, row in enumerate(records) if row["text_sha256"] == start["text_sha256"])
    records[idx] = {"witness": key}
    selection, _ = grades_for_selection(model, records, truth, case, protocol)
    baseline = read(OUT / "STAGE0.json")["cases"][case_id]
    chosen = selection["C1"]
    baseline_C1 = baseline["decisions"]["C1"] or 0
    passed = bool(usable_stop and raw and chosen and chosen["correct"] >= max(1007, baseline_C1)
                  and chosen["reencrypted"] == 9)
    windows = raw["windows"] if raw else []
    if accepted:
        witnesses = {row["window"]: row["witness"] for row in raw["accepted"]}
        for row in accepted:
            row.update(benchmark_grade(case, witnesses.get(row["window"], key), truth))
    return dict(tag=tag, case=case_id, method=raw["method"] if raw else tag.split("_", 1)[0].upper(),
                status=raw["status"] if raw else "NO_OUTPUT", usable_stop=usable_stop, passed=passed,
                start=start, final=final, correct_equivalence="Each difference is under a key reproducing all nine messages.",
                start_S=start_S, final_S=model.score(key["plaintext"]), planted_S=model.score(truth),
                baseline_C1=baseline_C1 or None, selection=selection, accepted=accepted,
                window_count=len(windows), exhausted=sum(w["stop"] == "EXHAUSTED" for w in windows),
                empty=sum(w["stop"] == "EMPTY" for w in windows),
                caps=sum(w["stop"] in {"WINDOW_TIME", "FILLING_LIMIT"} for w in windows),
                alternative_fillings=sum(w["fillings"] for w in windows),
                coverage=coverage(start_key["plaintext"], key["plaintext"], truth, raw),
                repair_peak_bytes=memory(timing), saved_pool_peak_bytes=baseline["saved_peak_bytes"])


def null_grade(protocol, runs):
    from cn1420_stages import validate_witness

    run = runs["pool_null"]
    raw = read(CHECK(run["output"])) if run["output"] else {}
    spec = protocol["null"]
    case = parse(CHECK(spec["solver_input"]))
    records = raw.get("certificates", [])
    for row in records:
        validate_witness(case, row)
    model, _, scores, order = scores_and_order(case, records, protocol)
    start_S = scores[order[0]]["S"] if records else None
    final_S = start_S
    timing = run["timing"]
    evaluable = bool("policy" in raw and timing["reaped"] and
                     (timing["returncode"] == 0 or timing["watchdog"] in {"time", "memory"}))
    repaired = runs.get("repair_null")
    accepted = []
    peaks = [memory(timing)]
    if records:
        evaluable = evaluable and bool(repaired and repaired["output"] and
                    (repaired["timing"]["returncode"] == 0 or repaired["timing"]["watchdog"] in {"time", "memory"}))
        if evaluable:
            seed = {"witness": records[order[0]]["witness"]}
            key, _, accepted = certified_final(read(CHECK(repaired["output"])), seed, case)
            records[order[0]] = {"witness": key}
            final_S = model.score(key["plaintext"])
            peaks.append(memory(repaired["timing"]))
    selection, readable = grades_for_selection(model, records, None, case, protocol)
    return dict(status=raw.get("status", "NO_OUTPUT"), certificates=len(records), accepted=accepted,
                evaluable=evaluable, start_S=start_S, final_S=final_S, selection=selection,
                readable_floor_certificates=readable, peak_bytes=max(peaks),
                clean=evaluable and not any(selection.values()) and readable == 0)


def write_handoff(protocol):
    text = """# CERTREPAIR fresh sealed 3/8 gate handoff

Lane 3 owns packet generation and sealing. Use the pushed CERTREPAIR freeze and
the same L1249 29-card framing, supplied readers and nine-message 3/8 prefix
shape. Freeze the fresh inputs and matched null before generating the plants.

Run the pinned adaptive P pool engine for 1,800 awake seconds with a cap of 400
distinct legal texts, then run the pinned REPAIR for 1,200 awake seconds from
the highest R2-scored certificate. Start null P at its frozen 1,200-second cap
and repair any legal pool it produces. Use the frozen 4 GiB limit and the same
C1 decision over the original pool with its leader replaced by the final repair.
The freeze records the exact commands, scoring assets and window search rules.

Seal the selected witnesses and decisions before revealing truth. Count a plant
only if at least 1,007 of 1,027 letters match and physical replay certifies every
difference under a legal key reproducing all nine ciphertexts. Require at least
three of four fresh plants and a clean matched null under the frozen null rule.
The present reused synthetic panel earns no fresh-gate credit.
"""
    (OUT / "HANDOFF.md").write_text(text)


def stage3():
    supervisor.begin(3)
    protocol = published()
    prior = checked_prior()
    sealed = read(OUT / "STAGE2.json")
    NEED(sealed["status"] == "SEALED_SYNTHETIC_OUTPUTS", "panel outputs must be sealed before grading")
    runs = sealed["runs"]
    entries = {"repair_EN_a": "EN_a", "repair_fi0": "cr_fi0", "repair_EN_c": "EN_c",
               "repair_en1": "cr_en1", "random_EN_a": "EN_a", "random_fi0": "cr_fi0"}
    rows = {tag: repair_grade(tag, case, runs[tag], prior, protocol)
            for tag, case in entries.items() if tag in runs}
    null = null_grade(protocol, runs)
    passes = sum(row["passed"] for tag, row in rows.items() if tag.startswith("repair_"))
    handoff = passes >= 3 and null["clean"]
    if handoff:
        write_handoff(protocol)
    supervisor.checkpoint("STAGE3", status="COMPLETE", cases=rows, null=null,
                          pass_count=passes, handoff=handoff, recovery_gate_credit=0)


def main():
    supervisor.configure()
    stages = {"0": stage0, "diagnose0": diagnose0, "1": stage1, "freeze": freeze,
              "2": stage2, "3": stage3}
    stage = sys.argv[1]
    try:
        stages[stage]()
    except Exception as error:
        supervisor.checkpoint(f"ERROR_{stage}", status="ERROR", error=repr(error))
        raise


if __name__ == "__main__":
    main()
