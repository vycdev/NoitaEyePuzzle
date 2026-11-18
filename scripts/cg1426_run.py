"""Run the bounded CLAUSEGUIDE synthetic puzzle ladder."""
from collections import Counter
from dataclasses import replace
from importlib.metadata import version
from pathlib import Path
import shutil
import subprocess
import sys

import cn1420_run as supervisor
from sc1409_replay_io import native_input, parse, pin, read, write

WORK = Path("generated/cg1426")
OUT = Path("results/clauseguide_1426_20261118")
PRIOR = Path("results/clauselean_1420_20261118")
FREEZE_1420 = "d63bc4f8b"
REPORT_1420 = "924c7fd14"
BASE = WORK / "stock/cn1420_pool.py"
BASE_CAP = 1800
GIB = supervisor.GIB

supervisor.WORK = WORK
supervisor.OUT = OUT
begin = supervisor.begin
checked = supervisor.checked
checkpoint = supervisor.checkpoint
children = supervisor.children
need = supervisor.need
sat_job = supervisor.sat_job

import cn1420_stages as previous_stage
from lb1394_common import select_r2


def stage0():
    begin(0)
    previous = read(PRIOR / "FREEZE.json")
    for item in previous["source_pins"]:
        checked(item)
    src = next(item for item in previous["source_pins"] if item["path"] == "scripts/cn1420_pool.py")
    BASE.write_bytes(subprocess.check_output(["git", "show", f"{FREEZE_1420}:{src['path']}"]))
    checked(src, BASE)
    compile(BASE.read_bytes(), str(BASE), "exec")
    case = read(checked(previous["stage1"]))["prepared"]["EN_a"]
    ref_path = PRIOR / "MAIN38A_EN_a.json"
    historical = subprocess.check_output(["git", "show", f"{REPORT_1420}:{ref_path}"])
    need(ref_path.read_bytes() == historical, "1420 EN_a receipt differs from its report commit")
    ref = read(ref_path)
    packet = checked(case["solver_input"])
    root = checked(case["root_export"]["root"])
    tag = "prefix_EN_a"
    timing = children([sat_job(tag, BASE, packet, root, BASE_CAP, 50, "adaptive")])[tag]
    output = WORK / "outputs" / f"{tag}.json"
    raw = read(output) if output.exists() else {}
    parsed = parse(packet)
    truth, _ = previous_stage.answer_for(case, parsed)
    replays = [previous_stage.validate_witness(parsed, row, truth)
               for row in raw.get("certificates", ())]
    hashes = [row["text_sha256"] for row in replays]
    first = replays[0] if replays else None
    want_first = ref["grading"]["first"]
    passed = (timing["returncode"] == 0 and timing["watchdog"] is None
              and first is not None and first["correct"] == want_first["correct"] == 966
              and first["text_sha256"] == want_first["text_sha256"]
              and raw.get("status") == ref["status"] == "TEXT_LIMIT"
              and len(hashes) == ref["grading"]["certificates"] == 50
              and hashes == ref["text_hashes"])
    checkpoint("STAGE0", status="PASS" if passed else "FAIL", engine=pin(BASE),
               prior=pin(ref_path), input=pin(packet), root=pin(root), timing=timing,
               output=pin(output) if output.exists() else None, stop=raw.get("status"),
               pool=len(hashes), prefix_matches=hashes == ref["text_hashes"], first=first,
               first_expected=want_first["text_sha256"],
               best=max((row["correct"] for row in replays), default=None),
               message_replays=sum(row["reencrypted"] for row in replays))
    need(passed, "frozen 1420 EN_a prefix did not reproduce")


CASES = ("EN_a", "EN_c", "cr_en1", "cr_fi0", "gate_null", "Q25_EN")
ARMS = {"P": (), "G": ("--guided",)}
ENGINE = Path("scripts/cg1426_pool.py")
RULES = ("C1", "R2", "R0_guarded")
MIN_CORRECT = 1007
POOL_LIMIT = 400
SELECTFI2 = Path("results/selectfi2_1422_20261118/PROTOCOL.json")


def working_copy(item, target, source=None):
    shutil.copyfile(checked(item, source), target)
    return pin(checked(item, target))


def prepare(previous):
    cases = {}
    prior_cases = read(checked(previous["stage1"]))["prepared"]
    for tag in CASES:
        spec = prior_cases[tag]
        packet = checked(spec["solver_input"])
        case = parse(packet)
        language = Path(case.lm).stem.removeprefix("lm_")
        need(language == spec["language"] and Path(case.source_model).name == f"S_{language}.bin",
             f"{tag}: model language differs from the 1420 packet")
        need((case.n, case.a, len(case.ciphertext), sum(map(len, case.ciphertext)), len(case.names))
             == (29, 27, 9, 1027, 0), f"{tag}: framing differs")
        known = sum(x is not None for row in case.crib for x in row)
        need(known == spec["known"] == (253 if tag == "Q25_EN" else 385), f"{tag}: crib count differs")
        if spec["untied_json"] is not None:
            observed, other = parse(checked(spec["input"])), read(checked(spec["untied_json"]))
            crib = [[None if x in (-1, None) else x for x in row] for row in other["crib"]]
            need((observed.ciphertext, observed.crib) == (case.ciphertext, case.crib)
                 == (other["ciphertext"], crib) and other["language"] == language,
                 f"{tag}: lane 3 packet differs from the 1420 input")
        local = WORK / "inputs" / f"{tag}.txt"
        local.write_text(packet.read_text().replace(case.lm, str(supervisor.asset(language, "lm")))
                         .replace(case.source_model, str(supervisor.asset(language, "S"))))
        need(parse(local) == replace(case, lm=str(supervisor.asset(language, "lm")),
                                    source_model=str(supervisor.asset(language, "S"))),
             f"{tag}: local packet changed beyond model paths")
        root = working_copy(spec["root_export"]["root"], local.with_suffix(".root.json"))
        cases[tag] = dict(solver_input=pin(local), root=root, language=language,
                          known=known, answer=spec["answer"], source=spec["solver_input"],
                          source_root=spec["root_export"]["root"])
    return cases


def job(tag, arm, packet, root, seconds, limit=POOL_LIMIT):
    return sat_job(tag, ENGINE, packet, root, seconds, limit, "adaptive", *ARMS[arm])


def local_control(tag, input_pin, root_pin, source=None, root_source=None):
    packet = WORK / "inputs" / f"{tag}.txt"
    root = WORK / "inputs" / f"{tag}.root.json"
    original = checked(input_pin, source)
    case = parse(original)
    packet.write_text(original.read_text().replace(case.lm, str(supervisor.asset("en", "lm")))
                      .replace(case.source_model, str(supervisor.asset("en", "S"))))
    need(parse(packet) == replace(case, lm=str(supervisor.asset("en", "lm")),
                                 source_model=str(supervisor.asset("en", "S"))),
         f"{tag}: local control changed beyond model paths")
    working_copy(root_pin, root, root_source)
    return packet, root


def toy_controls():
    old = read(supervisor.HISTORY / "RUN_toy_B.json")
    old_toys = read(PRIOR / "TOY_ORACLES.json")["cases"]
    by_toy = {
        "full": local_control("toy_full", old["input"], old["root"],
                              supervisor.LANE3 / "toy.txt", supervisor.LANE3 / "toy.root"),
        "short": (WORK / "inputs/toy_short.txt", WORK / "inputs/toy_short.root.json"),
    }
    # The short toy is the historical full toy clipped two characters per message.
    full = parse(by_toy["full"][0])
    tiny_cipher = [row[:max(1, len(row) - 2)] for row in full.ciphertext]
    short = replace(full, ciphertext=tiny_cipher, crib=[row[:len(short_row)]
                    for row, short_row in zip(full.crib, tiny_cipher, strict=True)])
    old_short, old_masks = map(Path, old_toys["toy_short"]["timing"]["command"][5:7])
    need(parse(old_short) == replace(short, lm=parse(old_short).lm,
                                    source_model=parse(old_short).source_model),
         "short toy differs from the fixed clipping rule")
    short_packet, short_root = by_toy["short"]
    native_input(short, short_packet, 90)
    old_manifest = {row["path"]: row for row in read(PRIOR / "BULK_MANIFEST.json")["files"]}
    working_copy(old_manifest[str(old_masks)], short_root)
    results = {}
    for label, (packet, root) in by_toy.items():
        case = parse(packet)
        oracle, counts = previous_stage.brute_force(case)
        expected = set(oracle)
        tags = {arm: f"toy_{label}_{arm}" for arm in ARMS}
        timings = children([job(tag, arm, packet, root, 120) for arm, tag in tags.items()])
        rows = {}
        for arm, tag in tags.items():
            path = output_path(tag)
            raw = read(path)
            records = raw["certificates"]
            observed = {tuple(map(tuple, row["witness"]["plaintext"])) for row in records}
            need(timings[tag]["returncode"] == 0 and raw["status"] == "EXHAUSTED"
                 and observed == expected and len(records) == len(expected),
                 f"{tag}: text set differs from brute force")
            replays = [previous_stage.validate_witness(case, row) for row in records]
            rows[arm] = dict(output=pin(path), timing=timings[tag], texts=len(records),
                             text_hashes=[row["text_sha256"] for row in replays],
                             reencryptions=sum(row["reencrypted"] for row in replays),
                             phase_emissions=raw["topology"].get("crib_phase_emissions", 0),
                             initial_cnf=raw["initial_cnf"], current_cnf=raw["current_cnf"])
        need(rows["G"]["phase_emissions"] > 0 and rows["P"]["phase_emissions"] == 0
             and rows["G"]["initial_cnf"] == rows["P"]["initial_cnf"],
             f"toy {label}: no guided emissions or different initial formula")
        results[label] = dict(**counts, input=pin(packet), root=pin(root), arms=rows)
    return results


def control_716():
    stock = read(PRIOR / "STAGE0.json")["controls"]["replay_1409_en1"]
    saved = read(checked(stock["output"]))
    expected, = saved["certificates"]
    packet, root = local_control("empty_716", stock["input"], stock["root"])
    tags = {arm: f"empty_716_{arm}" for arm in ARMS}
    timings = children([job(tag, arm, packet, root, 600, 1) for arm, tag in tags.items()])
    rows = {}
    fields = ("initial_cnf", "current_cnf", "sat", "complete_sat_models",
              "rejected_partial_models", "root_fixed", "fixed")
    case = parse(packet)
    for arm, tag in tags.items():
        raw = read(output_path(tag))
        record, = raw["certificates"]
        replay = previous_stage.validate_witness(case, record)
        matches = {key: raw[key] == saved[key] for key in fields}
        same_key = record["witness"] == expected["witness"]
        need(timings[tag]["returncode"] == 0 and raw["status"] == "TEXT_LIMIT"
             and raw["duplicate_text_models"] == 0 and "text_blocking_clauses" not in raw["topology"]
             and matches["initial_cnf"] and matches["root_fixed"], f"{tag}: empty pool differs at setup")
        rows[arm] = dict(same_key=same_key, same_text=record["text_sha256"] == expected["text_sha256"],
                         matches=matches, replay=replay, timing=timings[tag], output=pin(output_path(tag)),
                         phase_emissions=raw["topology"].get("crib_phase_emissions", 0))
        if arm == "P":
            need(same_key and all(matches.values()), f"{tag}: historical empty pool differs")
    return dict(input=pin(packet), root=pin(root), stock=stock["output"], arms=rows)


def stage1():
    begin(1)
    stage0_pin = pin(OUT / "STAGE0.json")
    need(read(checked(stage0_pin))["status"] == "PASS", "stage 0 is required")
    previous_path = PRIOR / "FREEZE.json"
    previous = read(previous_path)
    expected_tools = {key: previous[key] for key in ("python", "pysat", "numpy")}
    need(tool_versions() == expected_tools, "frozen 1420 package versions differ")
    scoring = previous["scoring"]
    scoring["assets"] = [working_copy(item, WORK / "assets" / Path(item["path"]).name)
                         for item in scoring["assets"]]
    for key in ("r2", "guard"):
        checked(scoring[key])
    cases = prepare(previous)
    replays = {tag: previous_stage.answer_for(spec, parse(checked(spec["solver_input"])))[1]
               for tag, spec in cases.items() if spec["answer"]}
    toys = toy_controls()
    empty = control_716()
    checkpoint("STAGE1", status="PASS", toys=toys, empty_pool_716=empty, planted_replays=replays)
    checkpoint("FREEZE", status="FROZEN_BEFORE_PILOT", step=1426, prior_freeze=pin(previous_path),
               prior_freeze_commit=FREEZE_1420, prior_report_commit=REPORT_1420,
               stage0=stage0_pin, stage1=pin(OUT / "STAGE1.json"), versions=tool_versions(),
               sources=[*previous["source_pins"], pin(ENGINE), pin(Path("scripts/cg1426_run.py")),
                        pin(Path("scripts/lb1394_common.py"))],
               selector_spec=pin(SELECTFI2), cases=cases, scoring=scoring,
               engine=previous["engine"] | dict(max_distinct_texts=POOL_LIMIT, arms=ARMS,
                   guidance=("Once per hidden emission, prefer the highest legal letter under the "
                             "frozen R2 5-gram table, scoring the letter and up to four contiguous "
                             "known followers given up to four contiguous known predecessors. "
                             "Use the short table row for short context and unigram for no context. "
                             "Sum scores across shared ciphertext-prefix emissions, break ties by "
                             "lowest letter, prefer other one-hot values false, and apply once "
                             "when the literal exists. Keep stock key phases. No phase refresh."),
                   packet_language="Matching lm_{language}.bin and S_{language}.bin packet labels."),
               pilot=dict(case="EN_a", seconds=600,
                          continue_rule="At least one arm has peak strictly below 3.5 GiB and (first > 966 or best > 999)."),
               comparison=dict(cases=["EN_a", "cr_fi0"], seconds=1800, restart_from_empty=True,
                               choose="Most C1 returns at >=1007/1027 with legal replays. Tie goes to P."),
               confirmation=dict(cases=["EN_c", "cr_en1"], seconds=1800,
                                 null="gate_null", null_seconds=1200,
                                 handoff="At least 3 of 4 plants under C1 and an evaluable null abstention."),
               quarter=dict(case="Q25_EN", seconds=2400),
               drop_order=["Stage 5 quarter", "Stage 4 null (last; mandatory for a handoff)"],
               rule="C1 returns R2 if it returns, else guarded R0. Report all three decisions.",
               budget=dict(awake=14400, case_memory=4 * GIB, minimum_free=6 * GIB, workers=2),
               synthetic_only=True, recovery_gate_credit=0)


def tool_versions():
    return dict(python=sys.version.split()[0], pysat=version("python-sat"), numpy=version("numpy"))


def output_path(tag):
    return WORK / "outputs" / f"{tag}.json"


def frozen():
    path = OUT / "FREEZE.json"
    protocol = read(path)
    content = subprocess.check_output(["git", "show", f"origin/main:{path}"], timeout=20)
    need(content == path.read_bytes(), "freeze has not reached origin main")
    need(protocol["versions"] == tool_versions(), "package versions changed")
    for item in [protocol["stage0"], protocol["stage1"], protocol["selector_spec"],
                 protocol["prior_freeze"], *protocol["sources"], *protocol["scoring"]["assets"],
                 protocol["scoring"]["r2"], protocol["scoring"]["guard"]]:
        checked(item)
    previous_stage.load_numpy()
    return protocol


def score_pool(tag, spec, run, scoring):
    raw = read(checked(run["output"])) if run["output"] else {}
    allowed = run["status"] not in {"CHILD_ERROR", "NO_SNAPSHOT", "STOPPED_BEFORE_FIRST_SNAPSHOT"}
    case = parse(checked(spec["solver_input"]))
    grade = previous_stage.pool_grade(case, tag, spec, raw, run["timing"]["cap_seconds"], scoring, allowed)
    ranked = sorted((row for row in grade["certificate_grades"] if row["eligible"]),
                    key=lambda row: (-row["S"], row["rank"]))
    all_raw = {row["text_sha256"]: row for row in raw.get("certificates", [])}
    r2_reference = select_r2([(row, bytes(x for body in all_raw[row["text_sha256"]]["witness"]["plaintext"]
                                          for x in body)) for row in ranked[:20]])
    need(grade["R2"] == r2_reference, f"{tag}: R2 differs from the exact frozen implementation")
    grade["C1"] = grade["R2"] or grade["R0_guarded"]
    grade["C1_rule"] = "R2" if grade["R2"] else "guarded R0" if grade["R0_guarded"] else None
    best = grade["best_correct"]
    grade["best_r2_rank"] = next((i for i, row in enumerate(ranked, 1)
                                   if best is not None and row["correct"] == best), None)
    grade["accuracy_distribution"] = dict(sorted(Counter(row["correct"] for row in ranked
                                                          if row["correct"] is not None).items()))
    grade["meets_98"] = {rule: previous_stage.returns(grade, rule) for rule in RULES}
    return grade


def batch(label, slots, protocol):
    jobs = []
    for case, arm, seconds in slots:
        spec = protocol["cases"][case]
        tag = f"{label}_{case}_{arm}"
        jobs.append(job(tag, arm, checked(spec["solver_input"]), checked(spec["root"]), seconds))
    timing = children(jobs)
    runs = {tag: previous_stage.profile_result(timing[tag]) for tag, _, _ in jobs}
    checkpoint(f"{label.upper()}_SEALED", status="SEALED_SYNTHETIC_OUTPUTS",
               rows={tag: {k: row[k] for k in ("status", "timing", "output")} for tag, row in runs.items()})
    receipts = []
    for (case, arm, _), (tag, _, _) in zip(slots, jobs, strict=True):
        run = runs[tag]
        need(run["status"] != "CHILD_ERROR", f"{tag}: solver error in {timing[tag]['log']['path']}")
        grading = score_pool(case, protocol["cases"][case], run, protocol["scoring"])
        stop = run["status"]
        peak = max(timing[tag]["sampled_rss_bytes"], timing[tag]["peak_rss_bytes"])
        path = OUT / f"{tag.upper()}.json"
        checkpoint(tag.upper(), **run, case=case, arm=arm, peak_bytes=peak, grading=grading)
        receipts.append(dict(case=case, arm=arm, receipt=pin(path), peak_bytes=peak, stop=stop,
                             pool=grading["certificates"], first=(grading["first"] or {}).get("correct"),
                             best=grading["best_correct"], best_r2_rank=grading["best_r2_rank"],
                             decisions={rule: grading[rule] for rule in RULES},
                             meets_98=grading["meets_98"]))
    return receipts


def stage2():
    begin(2)
    protocol = frozen()
    cfg = protocol["pilot"]
    rows = batch("pilot", [(cfg["case"], arm, cfg["seconds"]) for arm in ARMS], protocol)
    eligible = [row["arm"] for row in rows if row["peak_bytes"] < 3.5 * GIB
                and ((row["first"] or 0) > 966 or (row["best"] or 0) > 999)]
    checkpoint("STAGE2", status="CONTINUE" if eligible else "STOP", proceed=bool(eligible),
               passing_arms=eligible, cases=rows)


def stage3():
    begin(3)
    need(read(OUT / "STAGE2.json")["proceed"], "pilot continue rule failed")
    protocol = frozen()
    cfg = protocol["comparison"]
    rows = []
    for case in cfg["cases"]:
        rows.extend(batch(f"main_{case}", [(case, arm, cfg["seconds"]) for arm in ARMS], protocol))
    counts = {arm: {rule: sum(row["meets_98"][rule] for row in rows if row["arm"] == arm)
                    for rule in RULES} for arm in ARMS}
    winner = max(ARMS, key=lambda arm: counts[arm]["C1"])
    checkpoint("STAGE3", status="COMPLETE", counts=counts, better_arm=winner, cases=rows)


def stage4():
    begin(4)
    protocol = frozen()
    earlier = read(OUT / "STAGE3.json")
    arm = earlier["better_arm"]
    cfg = protocol["confirmation"]
    confirm = batch("confirm", [(case, arm, cfg["seconds"]) for case in cfg["cases"]], protocol)
    combined = [row for row in earlier["cases"] if row["arm"] == arm] + confirm
    counts = {rule: sum(row["meets_98"][rule] for row in combined) for rule in RULES}
    remaining = supervisor.deadline() - supervisor.awake()
    null = None
    null_clean = False
    if remaining > cfg["null_seconds"] + supervisor.RESERVE:
        begin("4_NULL")
        null, = batch("null", [(cfg["null"], arm, cfg["null_seconds"])], protocol)
        saved_null = read(checked(null["receipt"]))
        null_clean = previous_stage.clean_null(saved_null) and null["decisions"]["C1"] is None
    handoff = counts["C1"] >= 3 and null_clean
    checkpoint("STAGE4", status="COMPLETE" if null else "NULL_DROPPED_FOR_TIME",
               better_arm=arm, cases=confirm, counts_3_8=counts, null=null, null_clean=null_clean,
               handoff=handoff)
    if handoff:
        freeze_commit = subprocess.check_output(
            ["git", "log", "-1", "--format=%H", "--", str(OUT / "FREEZE.json")], text=True).strip()
        (OUT / "HANDOFF.md").write_text(
            "# CLAUSEGUIDE fresh 3/8 gate handoff\n\n"
            f"Arm **{arm}** returned {counts['C1']}/4 practice plants at at least 1,007 of 1,027 "
            f"letters under C1. R2 alone returned {counts['R2']}/4. The 1400 null abstained.\n\n"
            f"Use engine {freeze_commit}, [the protocol](FREEZE.json), 385 known letters, "
            "1,800 awake seconds per plant, a 1,200-second matched null budget and a 4 GiB watchdog "
            "per child. C1 uses R2 first, then guarded R0 with the packet's labelled language. "
            "Lane 3 freezes and seals a fresh gate with four plants and matched nulls. "
            "Require at least three returns with 98% accuracy and all nine messages re-encrypted "
            "exactly under legal keys, plus null abstentions. The practice runs carry zero gate credit.\n"
        )


def stage5():
    begin(5)
    stage4_result = read(OUT / "STAGE4.json")
    protocol = frozen()
    cfg = protocol["quarter"]
    remaining = supervisor.deadline() - supervisor.awake()
    if remaining <= cfg["seconds"] + supervisor.RESERVE:
        checkpoint("STAGE5", status="DROPPED_FOR_TIME", cases=[])
        return
    rows = batch("quarter", [(cfg["case"], stage4_result["better_arm"], cfg["seconds"])], protocol)
    checkpoint("STAGE5", status="COMPLETE", cases=rows)


def configure():
    OUT.mkdir(parents=True, exist_ok=True)
    start = OUT / "START.json"
    if not start.exists():
        write(start, dict(utc=supervisor.utc(), start_awake=supervisor.awake(),
                          measured_free_bytes=shutil.disk_usage(".").free,
                          hard_seconds=supervisor.HARD, worker_limit=2,
                          disk_floor_bytes=6 * GIB, watchdog_rss_bytes=4 * GIB))
    supervisor.configure()


if __name__ == "__main__":
    configure()
    stage = sys.argv[1]
    try:
        globals()[f"stage{stage}"]()
    except Exception as error:
        checkpoint(f"STAGE{stage}_ERROR", status="ERROR", error=repr(error))
        raise
