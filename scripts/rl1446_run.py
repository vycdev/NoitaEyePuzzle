"""Prepare and run a bounded deck-relation comparison on synthetic puzzles."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
from itertools import islice
from pathlib import Path
import shutil
import subprocess

import et1445_inputs as previous_inputs
import et1445_panel as c1
from lb1394_common import GIB, ROOT, awake, load, pin, rows, verify_pin, write
from pt1436_gate import need, physical, unpack
import pt1436_watch as watch
import rl1446_inputs as inputs
import rl1446_oracle as oracle
from rl1446_build import compile_argv

WORK = ROOT / "generated/rl1446"
OUT = ROOT / "results/relprune_1446_20261119"
OLD = ROOT / "results/eyeties_1445_20261119"
OLD_WORK = ROOT / "generated/et1445"
BINARY = WORK / "fast"
PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")
CASES = ("EN_a", "EN_c", "en1", "fi0")
WIDTH = 3911
FREEZE = "602ea57d10c1eb678abb34853b9c9747a8d0dd67"
REPORT = "37d22dc7103b25767d8d4e0d281277da7ae9a007"
START_UTC = "2026-11-19T03:46:39+00:00"
PILOT = "pilot_off_1_4_EN_c"
PILOT_CAP, PANEL_CAP = 600, 900
FIRST_DEPTHS = 16
BITE_RUNGS = ("0", "1_8", "1_4")
PLAN = OUT / "PROTOCOL.json"
NULL = inputs.NULL
watch.WORK, watch.OUT, watch.HARD = WORK, OUT, 12600


def setup():
    for dirname in ("tmp", "cache", "inputs", "runs"):
        (WORK / dirname).mkdir(exist_ok=True, parents=True)
    OUT.mkdir(exist_ok=True, parents=True)
    if not (OUT / "START.json").exists():
        initial_wall = datetime.fromisoformat(START_UTC)
        since = (datetime.now(timezone.utc) - initial_wall).total_seconds()
        write(OUT / "START.json", dict(utc=START_UTC, start_awake=awake()-since,
              start_free_display="100 GiB (df -h)", initialization_free_bytes=shutil.disk_usage(ROOT).free,
              hard_awake_seconds=watch.HARD, workers=2, rss_bytes=4*GIB, disk_floor_bytes=6*GIB))
    watch.setup()
    previous_inputs.WORK = WORK


def begin(name):
    watch.checkpoint(f"{name}_BEGIN")
    need(watch.elapsed() < watch.HARD - watch.CLOSEOUT, f"{name}: remaining awake budget exhausted")
    need(shutil.disk_usage(ROOT).free >= 6*GIB, f"{name}: disk below 6 GiB")


def verified(spec):
    path = ROOT / spec["path"]
    verify_pin(spec, path)
    return path


def git_bytes(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path.relative_to(ROOT)}"], timeout=30)


def native(tag):
    return WORK / "runs" / f"{tag}.json"


def stream(tag, suffix):
    return Path(f"{native(tag)}.{suffix}")


def clear_output(tag):
    output = native(tag)
    output.unlink(missing_ok=True)
    for artifact in output.parent.glob(f"{output.name}.*"):
        artifact.unlink()


def child(tag, packet, cap, *, binary=BINARY, flags=()):
    clear_output(tag)
    return tag, [binary, packet, native(tag), "--fixed-frontier", *flags], cap + 18


def diagnostic_children(calls):
    receipts = watch.children(calls)
    # A short process can exit between poll() and the macOS RSS sample.
    # Rerun that diagnostic under a clean watchdog, reaping both attempts.
    retries, earlier = [], {}
    for call in calls:
        tag = call[0]
        row = receipts[tag]
        if row.get("watchdog") == "live RSS unavailable" and row["seconds"] < 2:
            earlier[tag] = row
            clear_output(tag)
            retries.append(call)
    if retries:
        for tag, row in watch.children(retries).items():
            receipts[tag] = dict(row, rss_race_retry=earlier[tag])
    return receipts


def succeeded(tag, receipt):
    need(receipt.get("returncode") == 0 and not receipt.get("watchdog"),
         f"{tag}: child did not complete: {receipt}")
    return load(native(tag))


def branch_bytes(path, count):
    with path.open("rb") as source:
        lines = list(islice(source, count))
    need(len(lines) == count and all(line.endswith(b"\n") for line in lines),
         f"{path.name} has fewer than {count} completed branch records")
    return b"".join(lines)


def stage0():
    begin("STAGE0")
    plan_path = OLD / "PROTOCOL.json"
    report_path = OLD / "STAGE2.json"
    for commit, path in [(FREEZE, plan_path), (REPORT, report_path)]:
        need(git_bytes(commit, path) == path.read_bytes(), f"Published bytes differ for {path.name}")
    plan = load(plan_path)
    build = load(verified(next(x for x in plan["prerequisites"] if x["path"].endswith("/BUILD.json"))))
    bulk_manifest = OLD / "BULK_MANIFEST.json"
    need(git_bytes(REPORT, bulk_manifest) == bulk_manifest.read_bytes(), "Historical manifest differs")
    manifest = load(bulk_manifest)
    assets = load(ROOT / "results/pass716to38_1436_20261118/PROTOCOL.json")["assets"]
    tracker = next(item for item in manifest["artifacts"] if item["path"].endswith(f"/{PILOT}.tracker.txt"))
    specs = [plan["engine"], plan["tie_receipt"], plan["plant_receipt"], plan["null"],
             build["copy"], build["binary"], *build["dependencies"], *plan["sources"],
             plan["selector"]["r2"], plan["selector"]["guard"], *(spec for name, spec in assets.items() if name.endswith(".bin")),
             plan["jobs"][PILOT]["input"], tracker]
    inherited = load(OLD / "STAGE0_PINS.json")
    stage0_code = {f"scripts/{name}" for name in
                   ("pt1436_practice.py", "lb1394_common.py", "pt1436_gate.py", "pt1436_watch.py")}
    selector_pins = [spec for spec in inherited["pins"] if spec["path"] in stage0_code]
    need(len(selector_pins) == len(stage0_code), "Historical C1 and scheduler code pins unavailable")
    specs.extend(selector_pins)
    specs += [plan["plants"][tag][field] for tag in CASES for field in ("packet", "planted")]
    for spec in specs:
        verified(spec)
    old_row = load(report_path)["results"][PILOT]
    baseline = verified(old_row["output"])
    need(load(baseline)["expanded"] == old_row["native"]["expanded"] == 64939
         and old_row["depth"]["enqueued"] == 10, "Unexpected historical baseline")
    old_trace = Path(f"{baseline}.expansions.jsonl")
    watch.checkpoint("PINS", status="PASS", freeze=FREEZE, report=REPORT, pins=specs,
                     historic_pilot=pin(baseline), historic_manifest=pin(bulk_manifest),
                     c1_implementation=selector_pins)
    historical_packet = verified(plan["jobs"][PILOT]["input"])
    fields = historical_packet.read_text().splitlines(keepends=True)
    tracker, limit, mode = fields[-1].split()
    need(limit == "0" and mode == "frequent", "Historical packet options changed")
    fields[-1] = f"{tracker} 150 {mode}\n"
    packet = WORK / "inputs/replay_off.txt"
    packet.write_text("".join(fields))
    tag = "replay_off"
    timing = diagnostic_children([child(tag, packet, 90, binary=verified(plan["engine"]))])[tag]
    row = succeeded(tag, timing)
    actual = branch_bytes(stream(tag, "expansions.jsonl"), 150)
    expected = branch_bytes(old_trace, 150)
    need(row["status"] == "NODE_LIMIT" and row["expanded"] == 150 and actual == expected,
         "Stage 0 OFF trace failed the 150-branch byte replay")
    recorded_trace = next((item for item in manifest["artifacts"] if item["path"] ==
                           str(old_trace.relative_to(ROOT))), None)
    need(recorded_trace is not None, "Historical trace pin missing from published manifest")
    verified(recorded_trace)
    watch.checkpoint("STAGE0", status="PASS", verified_historic_trace=recorded_trace,
                     historic_expanded=64939, historic_planted_depth=10, historic_certificates=0,
                     identical_branch_records=150, replay_bytes=len(actual),
                     branch_sha256=sha256(actual).hexdigest(), input=pin(packet), timing=timing)



def previous_plan():
    return load(OLD / "PROTOCOL.json")


def make_packet(tag, case, cap, **options):
    return previous_inputs.packet(tag, case, cap, **options)


def case_data(plan):
    records = {}
    for tag, spec in plan["plants"].items():
        records[tag] = tuple(load(verified(spec[k])) for k in ("packet", "planted"))
    return records


def file_for(tag, relation):
    return WORK / "inputs" / f"{tag}.{relation.lower()}.txt"


def relation_flags(plan, tag, arm):
    if arm == "OFF":
        return ()
    return "--relations", verified(plan["relation_files"][tag][arm])


def empty_check():
    path = WORK / "inputs/replay_off.txt"
    empty = inputs.relation_file(WORK / "inputs/empty.rel.txt", [])
    tags = ("empty_off", "empty_rel")
    tests = [child(tags[0], path, 90), child(tags[1], path, 90, flags=("--relations", empty))]
    timings = diagnostic_children(tests)
    trace = branch_bytes(stream("replay_off", "expansions.jsonl"), 150)
    results = {}
    for tag in tags:
        row = succeeded(tag, timings[tag])
        need(row["status"] == "NODE_LIMIT" and row["expanded"] == 150, "Empty arm lost its node limit")
        need(branch_bytes(stream(tag, "expansions.jsonl"), 150) == trace, "Empty arm changed branch bytes")
        results[tag] = {key: row[key] for key in ("enqueued", "expanded", "frontier_peak", "frontier_cap",
                                                  "trace_queries", "propagated_children", "beam_pruned")}
    need(results[tags[0]] == results[tags[1]], "Empty arm changed deterministic counters")
    need(stream(tags[0], "observation.json").read_bytes() ==
         stream(tags[1], "observation.json").read_bytes(), "Empty arm observation differs")
    return dict(records=150, sha256=sha256(trace).hexdigest(), counts=results, timing=timings)


def check_plants(cases, plan):
    records, calls = {}, []
    for tag, (case, key) in cases.items():
        masked, _ = inputs.clues_at(case, key, "3_8")
        packet = make_packet(f"fixed_{tag}", masked, 30, pinned_key=key, width=WIDTH, enum_limit=1)
        physical(key, unpack(packet))
        for arm in ("REL", "SHUFFLED"):
            test = f"fixed_{tag}_{arm.lower()}"
            chart = plan["tables"][tag][arm]
            failures = inputs.relation_failures(key, chart)
            need(bool(failures) == (arm == "SHUFFLED"), f"Unexpected planted failure for {test}")
            calls.append(child(test, packet, 30, flags=relation_flags(plan, tag, arm)))
            records[test] = dict(case=tag, arm=arm, packet=pin(packet), failures=failures)
    timings = diagnostic_children(calls)
    for test, record in records.items():
        result = succeeded(test, timings[test])
        record.update(status=result["status"], certificates=result["distinct_texts"],
                      relations=load(stream(test, "relations.json")), timing=timings[test])
        if record["arm"] == "SHUFFLED":
            need(result["status"] == "UNSAT" and not result["distinct_texts"],
                 f"Native wrong chart admitted the planted key for {test}")
            continue
        item, = rows(stream(test, "texts.jsonl"))
        case, key = cases[record["case"]]
        proof = item["witness"]
        truth = physical(key, unpack(verified(record["packet"])))
        need(result["status"] == "SAT" and physical(proof, unpack(verified(record["packet"]))) == truth
             and not inputs.relation_failures(proof, plan["tables"][record["case"]]["REL"]),
             f"Native legal proof differs for {test}")
        record.update(verified_characters=len(truth), messages=len(case["ciphertext"]))
    return records


def toy_checks():
    proofs = {}
    for base in range(0, 24, 6):
        calls, prepared = [], {}
        for index in range(base, base+6):
            case, moves, chart, baseline, related, attempt = oracle.sample(index)
            packet = make_packet(f"toy_{index:02}", case, 15, pinned_key=dict(q=[-1]*7, T=moves),
                                 n=7, a=3, width=0)
            path = inputs.relation_file(file_for(f"toy_{index:02}", "rel"), chart)
            variants = [("off", (), baseline, []), ("rel", ("--relations", path), related, chart)]
            if index == 0:
                variants.append(("empty", ("--relations", WORK / "inputs/empty.rel.txt"), baseline, []))
            for arm, flags, expected, relation in variants:
                tag = f"toy_{index:02}_{arm}"
                calls.append(child(tag, packet, 15, flags=flags))
                prepared[tag] = (case, moves, expected, relation, attempt)
        timings = diagnostic_children(calls)
        for tag, (case, moves, expected, relation, attempt) in prepared.items():
            result = succeeded(tag, timings[tag])
            need(result["status"] == "ALL" and result["beam_pruned"] == 0,
                 f"{tag} did not finish exact exhaustion")
            proof = oracle.grade(stream(tag, "texts.jsonl"), expected, case, moves, relation)
            telemetry = load(stream(tag, "relations.json")) if relation else None
            proofs[tag] = dict(proof, expanded=result["expanded"], relations=telemetry,
                               draw=attempt, branch_trace=pin(stream(tag, "expansions.jsonl")),
                               timing=timings[tag])
        watch.checkpoint("TOY_PROGRESS", completed=min(24, base+6))
    for suffix in ("expansions.jsonl", "observation.json"):
        need(stream("toy_00_off", suffix).read_bytes() == stream("toy_00_empty", suffix).read_bytes(),
             "Empty toy branch or observation bytes differ")
    need(oracle.normalize(stream("toy_00_off", "texts.jsonl")) ==
         oracle.normalize(stream("toy_00_empty", "texts.jsonl")), "Empty toy certificate bytes differ")
    checks = [row["relations"] for row in proofs.values() if row["relations"]]
    watch.checkpoint("TOY", status="PASS", cases=24, decks_each=5040,
                     fixed_move_catalogue=True, empty_certificates_identical=True,
                     cycle_rejections=sum(row["cycle_rejections"] for row in checks),
                     name_rejections=sum(row["name_rejections"] for row in checks),
                     results=proofs)


def build_plan(historical, cases, tables, null_path, relation_files):
    jobs = {}
    null = load(null_path)

    def add(tag, case_name, rung, arm, seconds, section):
        case, key = cases[case_name] if case_name in cases else (null, None)
        masked, limits = inputs.clues_at(case, key, rung)
        packet = make_packet(tag, masked, seconds, observer=key, width=WIDTH)
        tracker = WORK / "inputs" / f"{tag}.tracker.txt"
        jobs[tag] = dict(case=case_name, rung=rung, arm=arm, cap=seconds, section=section,
                         input=pin(packet), tracker=pin(tracker) if key else None, ties=None,
                         language=case["language"], prefixes=limits, clues=sum(limits))

    add("pilot_rel", "EN_c", "1_4", "REL", PILOT_CAP, "pilot")
    for rung in ("1_4", "1_8", "0", "3_8"):
        for case in CASES:
            add(f"panel_rel_{rung}_{case}", case, rung, "REL", PANEL_CAP, "panel")
            if rung == "3_8":
                add(f"panel_off_{rung}_{case}", case, rung, "OFF", PANEL_CAP, "reference")
        for case in ("EN_c", "fi0"):
            add(f"control_{rung}_{case}", case, rung, "SHUFFLED", PANEL_CAP, "shuffled")
        add(f"control_{rung}_{NULL}", NULL, rung, "REL", PANEL_CAP, "shuffled")
    for rung in BITE_RUNGS:
        for case in CASES:
            add(f"bite_{rung}_{case}", case, rung, "REL", 90, "bite")

    # The pilot retains the frozen 1445 mask, options and observational key.
    old_packet = verified(historical["jobs"][PILOT]["input"])
    new_packet = verified(jobs["pilot_rel"]["input"])
    old_fields, new_fields = old_packet.read_text().splitlines(), new_packet.read_text().splitlines()
    need(old_fields[:-1] == new_fields[:-1] and old_fields[-1].split()[1:] ==
         new_fields[-1].split()[1:], "REL pilot is not matched to historical OFF")
    tracker_path = Path(old_fields[-1].split()[0])
    need(tracker_path.read_bytes() == verified(jobs["pilot_rel"]["tracker"]).read_bytes(),
         "REL pilot tracker differs from OFF")
    return dict(status="FROZEN BEFORE THE BITE, TIMED PILOT AND PANEL",
                prior_freeze=FREEZE, prior_report=REPORT, engine=pin(BINARY),
                sources=[pin(path) for path in sorted((ROOT / "scripts").glob("rl1446_*"))
                         if path.name != "rl1446_close.py"],
                prerequisites=[pin(OUT / name) for name in (
                    "PINS.json", "STAGE0.json", "BUILD.json", "EMPTY.json", "TOY.json", "PLANT_CHECKS.json")],
                selector=historical["selector"], width=WIDTH, plants=historical["plants"],
                null=pin(null_path), tables=tables, relation_files=relation_files, jobs=jobs,
                windows=pin(previous_inputs.WINDOWS), shuffle_seed=inputs.SHUFFLE_SEED,
                bite=dict(rungs=BITE_RUNGS, scopes="Actual OFF binary siblings on the planted path",
                          sample="Every base-legal, prefix-compatible sibling over the first 16 depths "
                                 "starting when REL first applies on the planted path. Also report "
                                 "any observed opportunity up to the historic OFF depth 10.",
                          go="At one rung at least two cases each lose half or more of these siblings; "
                             "their complete planted paths survive REL and are rejected by SHUFFLED."),
                pilot=dict(seconds=PILOT_CAP, case="EN_c", rung="1_4",
                           go="Any legal certificate or deeper planted-compatible enqueue than OFF depth 10"),
                panel=dict(seconds=PANEL_CAP, ladder=["1_4", "1_8", "0"], fallback="3_8",
                           follow="Stop at first rung with fewer than three passes. If quarter fails, "
                                  "run 3/8 REL and, if time allows, matching 3/8 OFF.",
                           controls=["SHUFFLED EN_c", "SHUFFLED fi0", "REL applied to relabelled null"],
                           control_rung="Lowest passing rung, or last completed rung if none pass",
                           drop_order=["0 rung", "3/8 OFF", "SHUFFLED fi0"]),
                pass_rule=dict(cases=3, minimum_correct=1007,
                               equivalence="Independent full physical replay, legal moves and names, "
                                           "same entire ciphertext from planted and recovered keys.",
                               controls="Require C1 abstention and zero certificates at the readability floor."),
                limits=dict(awake_seconds=watch.HARD, workers=2, rss_bytes=4*GIB, disk_bytes=6*GIB,
                            outer_child_grace_seconds=18))


def stage1():
    begin("STAGE1")
    need(load(OUT / "STAGE0.json")["status"] == "PASS", "OFF replay failed")
    historical = previous_plan()
    cases = case_data(historical)
    windows = load(previous_inputs.WINDOWS)["selections"]["S3"]["original_windows"]
    old_ties = load(verified(historical["tie_receipt"]))
    need(windows == old_ties["original_windows"] and len(windows) == 18, "Window inventory differs")
    original_null = load(verified(historical["null"]))
    relabelled, null_proof = inputs.relabel_null(original_null, windows)
    null_path = WORK / "inputs/null.case.json"
    write(null_path, relabelled)
    tables = inputs.read_tables({tag: case for tag, (case, _) in cases.items()}, relabelled, windows)
    relation_files = {
        tag: {arm: pin(inputs.relation_file(file_for(tag, arm), table))
              for arm, table in arms.items() if table}
        for tag, arms in tables.items()
    }
    timing = watch.children([("build", compile_argv(WORK, OLD_WORK), 90)])["build"]
    need(timing.get("returncode") == 0 and not timing.get("watchdog"), "REL compilation failed")
    watch.checkpoint("BUILD", status="PASS", timing=timing, parent=pin(OLD_WORK / "fast.cpp"),
                     source=pin(WORK / "fast.cpp"), binary=pin(BINARY))
    watch.checkpoint("EMPTY", status="PASS", **empty_check())
    toy_checks()
    records = check_plants(cases, dict(tables=tables, relation_files=relation_files))
    watch.checkpoint("PLANT_CHECKS", status="PASS", legal_keys=4, wrong_pi_rejects=4,
                     null_certificate=null_proof, results=records)
    plan = build_plan(historical, cases, tables, null_path, relation_files)
    write(PLAN, plan)
    watch.checkpoint("STAGE1", status="PASS", windows=18, exhaustive_toys=24,
                     protocol=pin(PLAN), tests=len(records), prepared_jobs=len(plan["jobs"]))


def published():
    need(git_bytes("origin/main", PLAN) == PLAN.read_bytes(), "Publish exact local freeze before running")
    plan = load(PLAN)
    for spec in [plan["engine"], plan["null"], plan["windows"], *plan["sources"],
                 *plan["prerequisites"], plan["selector"]["r2"], plan["selector"]["guard"]]:
        verified(spec)
    return plan


def bite_stats(records):
    need(records and records[-1].get("end") and
         [row["depth"] for row in records] == list(range(len(records))), "Incomplete planted path")
    first = next((row for row in records if row["planted_rel"]["applies"]), None)
    need(first is not None, "REL never applied on a full planted path")
    start = first["depth"]
    first_shuffled = next((row for row in records if row["planted_shuffled"]["applies"]), None)
    shuffled_kill = next((row for row in records if row["planted_shuffled"]["rejects"]), None)
    siblings = [row for row in records if row.get("base_suffix")]
    surviving = not any(row["planted_rel"]["rejects"] for row in records)

    def summarize(scope):
        return dict(wrong_branches=len(scope),
                    rel_applied=sum(row["sibling_rel"]["applies"] for row in scope),
                    shuffled_applied=sum(row["sibling_shuffled"]["applies"] for row in scope),
                    rel_killed=sum(row["sibling_rel"]["rejects"] for row in scope),
                    shuffled_killed=sum(row["sibling_shuffled"]["rejects"] for row in scope))

    early = summarize([row for row in siblings if row["sibling_depth"] <= 10])
    scored = summarize([row for row in siblings if start <= row["sibling_depth"] < start+FIRST_DEPTHS])
    counts = summarize(siblings)
    gate = (scored["wrong_branches"] > 0 and 2*scored["rel_killed"] >= scored["wrong_branches"]
            and surviving and shuffled_kill is not None)
    first_sibling = next((row["sibling_depth"] for row in siblings if row["sibling_rel"]["applies"]), None)
    first_sibling_kill = next((row["sibling_depth"] for row in siblings
                               if row["sibling_rel"]["rejects"]), None)
    return dict(first_planted_depth=start, first_window=first["planted_rel"]["first_window"],
                first_wrong_applied_depth=first_sibling, first_wrong_kill_depth=first_sibling_kill,
                planted_rel_survives=surviving, last_planted_depth=records[-1]["depth"],
                shuffled_first_depth=first_shuffled["depth"] if first_shuffled else None,
                shuffled_planted_kill_depth=shuffled_kill["depth"] if shuffled_kill else None,
                through_depth_10=early, first_16_depths=scored, entire_path=counts, qualifies=gate)


def stage2():
    begin("STAGE2")
    plan = published()
    results = {}
    for rung in BITE_RUNGS:
        calls = []
        for case in CASES:
            tag = f"bite_{rung}_{case}"
            job = plan["jobs"][tag]
            packet = verified(job["input"])
            verified(job["tracker"])
            flags = relation_flags(plan, case, "REL") + ("--bite",
                     verified(plan["relation_files"][case]["SHUFFLED"]))
            calls.append(child(tag, packet, job["cap"], flags=flags))
        timings = diagnostic_children(calls)
        results[rung] = {}
        for case in CASES:
            tag = f"bite_{rung}_{case}"
            result = succeeded(tag, timings[tag])
            need(result["status"] == "BITE_COMPLETE", f"Incomplete forced walk for {tag}")
            trace = stream(tag, "bite.jsonl")
            results[rung][case] = dict(bite_stats(list(rows(trace))), timing=timings[tag], trace=pin(trace))
        watch.checkpoint(f"BITE_{rung}", status="PASS", cases=results[rung])
    qualifying = {rung: [case for case, row in records.items() if row["qualifies"]]
                  for rung, records in results.items()}
    need(all(row["planted_rel_survives"] for records in results.values() for row in records.values()),
         "REL rejected a planted branch during the walk")
    go = any(len(cases) >= 2 for cases in qualifying.values())
    watch.checkpoint("STAGE2", status="PASS", go=go, qualifying=qualifying,
                     historical_off_depth=10, probes=12,
                     link=None if go else "Fewer than two plants lost half of the wrong siblings at one rung.")


def execute(plan, tags):
    c1.WORK, c1.native, c1.stream, c1.endpoint = WORK, native, stream, succeeded
    calls = []
    for tag in tags:
        job = plan["jobs"][tag]
        packet = verified(job["input"])
        if job["tracker"]:
            verified(job["tracker"])
        calls.append(child(tag, packet, job["cap"], flags=relation_flags(plan, job["case"], job["arm"])))
    timings = watch.children(calls)
    results = {}
    for tag in tags:
        job = plan["jobs"][tag]
        record = c1.grade(tag, job, timings[tag], plan)
        if job["arm"] != "OFF" and record["status"] != "CHILD_INCOMPLETE":
            chart = plan["tables"][job["case"]][job["arm"]]
            for entry in rows(stream(tag, "texts.jsonl")):
                need(not inputs.relation_failures(entry["witness"], chart),
                     f"{tag}: independently checked certificate violates the native deck rule")
            record["relations"] = load(stream(tag, "relations.json"))
            if job["arm"] == "SHUFFLED":
                record["planted_satisfies_arm"] = False
                record["pass_98"] = False
                record["link"] = "Shuffled chart rules out the planted key"
        results[tag] = record
    return results


def stage3():
    begin("STAGE3")
    bite = load(OUT / "STAGE2.json")
    if not bite["go"]:
        watch.checkpoint("STAGE3", status="SKIPPED", go=False, reason=bite["link"])
        return
    plan = published()
    result = execute(plan, ["pilot_rel"])["pilot_rel"]
    depth = result.get("depth", {}).get("enqueued", -1)
    go = bool(result.get("certificates") or depth > 10)
    link = result.get("link")
    if not go and "relations" in result:
        telemetry = result["relations"]
        if not telemetry["active_checks"]:
            link = "No explored branch fixed both starting decks before the time cap."
        elif not (telemetry["cycle_rejections"] or telemetry["name_rejections"]):
            link = "The deck check activated without ruling out any explored branch."
        else:
            link = "The deck check pruned explored branches without reaching a deeper planted branch."
    watch.checkpoint("STAGE3", status="PASS" if result["status"] != "CHILD_INCOMPLETE" else "INCOMPLETE",
                     historical_off_depth=10, historical_off_expanded=64939,
                     go=go, link=link, result=result)


def enough(batches):
    return watch.elapsed() + batches*(PANEL_CAP+18) < watch.HARD - watch.CLOSEOUT


def stage4():
    begin("STAGE4")
    pilot = load(OUT / "STAGE3.json")
    if not pilot["go"]:
        watch.checkpoint("STAGE4", status="SKIPPED", reason=pilot.get("link", pilot.get("reason")))
        return
    plan = published()
    rungs, passing, last, dropped = {}, None, None, []
    for rung in ("1_4", "1_8", "0", "3_8"):
        if rung == "3_8" and rungs["1_4"]["passed"] >= 3:
            break
        if rung in ("1_8", "0") and (last is None or rungs[last]["passed"] < 3):
            continue
        if not enough(3):
            dropped.append(rung)
            if rung == "0":
                break
            raise TimeoutError(f"Insufficient awake time for rung {rung} and mandatory controls")
        begin(f"RUNG_{rung}")
        results = execute(plan, [f"panel_rel_{rung}_{case}" for case in CASES])
        passed = sum(bool(row.get("pass_98")) for row in results.values())
        rungs[rung] = dict(passed=passed, results=results)
        watch.checkpoint(f"RUNG_{rung}", **rungs[rung])
        last = rung
        if passed >= 3:
            passing = rung
    need(last is not None, "No panel rung ran")
    control_rung = passing or last
    off, controls = {}, {}
    if last == "3_8":
        if enough(4):
            begin("OFF_REFERENCE")
            off = execute(plan, [f"panel_off_3_8_{case}" for case in CASES])
            watch.checkpoint("OFF_REFERENCE", results=off)
        else:
            dropped.append("3/8 OFF")
    targets = ["EN_c", NULL]
    if enough(2):
        targets.append("fi0")
    else:
        dropped.append("SHUFFLED fi0")
    begin("CONTROLS")
    controls = execute(plan, [f"control_{control_rung}_{case}" for case in targets])
    clean = all(row.get("null_clean") for row in controls.values())
    watch.checkpoint("CONTROLS", rung=control_rung, clean=clean, results=controls)
    if passing and clean and len(controls) == 3:
        handoff = OUT / "HANDOFF.md"
        handoff.write_text(
            f"# Draft handoff for a sealed eye-shaped gate\n\n"
            f"The disclosed practice panel passed at {passing.replace('_', '/')} known. "
            "Use the exact frozen REL code, width 3,911, C1 rule and per-case budget in PROTOCOL.json. "
            "Freeze a fresh run with four unpublished eye-shaped plants and matched nulls, derive each "
            "partial glyph chart using only the packet ciphertext and window coordinates, remove all "
            "truth trackers, seal every output, then reveal and independently grade. Require at least "
            "three qualifying plants with 98% correct, legal exact re-encryption and ciphertext equivalence. "
            "Require clean nulls. Lane 3 can submit after its active job and grading finish.\n"
        )
    watch.checkpoint("STAGE4", status="PASS", best_practice_rung=passing, control_rung=control_rung,
                     controls_clean=clean, rungs=rungs, off=off, controls=controls, dropped=dropped)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("stage0", "stage1", "stage2", "stage3", "stage4"))
    args = parser.parse_args()
    setup()
    try:
        globals()[args.phase]()
        (OUT / f"{args.phase.upper()}_ERROR.json").unlink(missing_ok=True)
    except Exception as error:
        watch.checkpoint(f"{args.phase.upper()}_ERROR", status="INCOMPLETE", error=str(error))
        raise
