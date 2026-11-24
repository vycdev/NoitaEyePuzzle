"""Freeze, publish, and independently grade the step 1725 practice panel."""
from collections import Counter
import os
from pathlib import Path
import sys

import hf1715_run as v2
import hl1712_run as baseline
import rn1718_run as v3
import sp1710_fresh as frozen
import sp1710_run as history
from ft1578_runtime import ROOT, awake, free_disk, pin, read, verify, write
import s57_1725_run as run
from s57_1725_packets import cuts_for, tag_for

ORDER = ("en0", "fi0", "en-shuffle", "fi-shuffle", "en1", "fi1")
FORECAST = dict(en=2057, fi=1945, shuffle=180, panel=8364)
GENERATION_CAP = 600
OPTIONAL_GENERATION = 360
# Covers watchdog polling, controller checks, and publication around the full caps.
CASE_OVERHEAD = 45
SCRIPTS = ("run", "exec", "worker", "packets", "panel")


def goal(label, mode="sealed", rung=899):
    if label.endswith("-shuffle"):
        return tag_for(mode, rung, label[:2] + "0") + "-shuffle"
    return tag_for(mode, rung, label)


def out(label):
    return run.OUT / f"{label}.json"


def single_case_limit(label, caps):
    from hf1715_rerank import CAP
    from rn1718_names import NAME_CAP

    if label.endswith("-shuffle"):
        return caps["shuffle"] + CASE_OVERHEAD
    return 16 * caps["proposal"] + CAP + NAME_CAP + caps["engine"] + caps["repair"] + CASE_OVERHEAD


def git(*args, **kwargs):
    v2.hard_end = run.hard_end
    return v2.git(*args, **kwargs)


def existing_commit(path):
    return git("log", "-1", "--format=%H", "--", path.relative_to(ROOT), capture=True).stdout.strip()


def confirm(path):
    commit = existing_commit(path)
    assert commit, f"Missing commit for {path.name}"
    v2.match_commit(commit, path)
    git("merge-base", "--is-ancestor", commit, "refs/remotes/origin/main")
    return commit


def publish(title, path, *more):
    # A retry after an interrupted push publishes the existing immutable receipt.
    commit = existing_commit(path)
    if not commit:
        v2.hard_end = run.hard_end
        v2.publish(title, [path, *more])
    else:
        v2.match_commit(commit, path)
        if git("merge-base", "--is-ancestor", commit, "refs/remotes/origin/main",
               check=False).returncode:
            for _ in range(6):
                if git("push", "origin", "main", check=False).returncode == 0:
                    break
                git("pull", "--rebase", "origin", "main")
    return confirm(path)


def preregister():
    end = run.begin(1, 1200)
    stage0 = read(out("STAGE0"))
    assert stage0["status"] == "PASS"
    path = out("PREREGISTRATION")
    scripts = [ROOT / f"scripts/s57_1725_{name}.py" for name in SCRIPTS]
    prior = read(run.V3 / "PREREGISTRATION.json")
    if not path.is_file():
        rule = prior["pass_rule"] | dict(scope="Synthetic 57-card L1249 practice with 899 supplied letters")
        caps = stage0["caps"]
        run.checkpoint(
            "PREREGISTRATION", status="FROZEN_BEFORE_PACKET_GENERATION",
            pipeline="v3", inherited_revision=run.FREEZE_REV, cards=57, law="L1249",
            supplied=899, hidden=128, cuts=cuts_for(899), case_order=ORDER,
            caps=caps, starts=16, handoff_awake_seconds=60, names_awake_seconds=180,
            generation_cap=GENERATION_CAP, optional_generation_cap=OPTIONAL_GENERATION,
            case_launch_bounds={case: single_case_limit(case, caps) for case in ORDER},
            forecast=FORECAST, forecast_source=pin(run.LADDER / "STAGE3.json"),
            reserve_awake_seconds=run.RESERVE, pass_rule=rule,
            generator="1712 source and key draw and matched-suffix shuffle, with the 1722 899-letter mask. "
                      "Use two local editions per language, fresh 63-bit seeds, disjoint offsets within used "
                      "editions, four distinct full texts, and one shuffle matched to each first plant.",
            two_session_rule="Continue any remaining cases in the next lane 3 step in the same order "
                             "and under the same freeze. Grade only after all six decisions are on origin main.",
            solver_sequence="16 starts, v2 glyph-path reranking, v3 reset reassignment, engine, then "
                            "exact row repair on engine cap or error. Each shuffle receives the full "
                            "inherited proof allocation and the first plant's selected proposal.",
            boundary="The evaluator directory and extracted corpus subdirectory have mode 000 before "
                     "search. The guarded solver receives packet and root paths only for current inputs "
                     "and has an audit hook that denies access to the sealed directories.",
            miss_oracles="Compare selected and planted reset names and move rows. Replay supplied paths "
                         "with either component fixed and both fixed. Count used and total planted "
                         "rows missing from stored candidate menus separately.",
            optional="Only after all six decisions are pushed and graded, allow one fresh opened English "
                     "840-letter plant and its shuffle if the measured forecast plus the reserve fits.",
            worker_count=1, rss_limit_bytes=5 << 30, code=[pin(p) for p in scripts],
            frozen_code=stage0["code"], v3=pin(run.V3 / "FREEZE_V3.json"),
            baseline=pin(run.BASE / "FREEZE.json"),
            memory_source=stage0["memory_source"])
    assert awake() < end
    commit = publish("Preregister the sealed 57-card 899-letter puzzle panel", path,
                     *scripts, out("START"), out("STAGE0_START"), out("STAGE0"),
                     out("STAGE1_START"), run.WORK / ".gitignore")
    assert awake() < end
    run.checkpoint("PREREGISTRATION_PUSH", status="PUSHED", commit=commit)


def ensure_freeze():
    confirm(out("PREREGISTRATION"))
    plan = read(out("PREREGISTRATION"))
    assert plan["case_order"] == list(ORDER) and plan["caps"] == run.bind()
    for row in (*plan["code"], *plan["frozen_code"], plan["v3"], plan["baseline"], plan["memory_source"]):
        verify(row)
    return plan


def seal_paths():
    return (run.WORK / "sealed-899-evaluator", run.WORK / "sealed-899-corpora/sources")


def locked():
    for path in seal_paths():
        assert path.stat().st_mode & 0o777 == 0, f"Evaluator input not sealed: {path}"


def draw(mode, rung, end, cap):
    path = run.WORK / f"{mode}-{rung}-intake.json"
    timing = None
    if not path.is_file():
        timing = run.launch("s57_1725_worker.py", ("generate", mode, rung, path),
                            f"{mode}-{rung}-generate", cap, end)
        assert history.good(timing), (timing, (ROOT / timing["log"]["path"]).read_text())
    intake = read(path)
    labels = ORDER if mode == "sealed" else ("en0", "en-shuffle")
    assert set(intake["inputs"]) == {goal(label, mode, rung) for label in labels}
    assert len(intake["commitments"]) == (4 if mode == "sealed" else 1)
    assert intake["fresh_text_checked"] and intake["distinct_editions"]
    for pair in intake["inputs"].values():
        run.pair_of(pair)
    return intake, timing


def draw_sealed():
    plan = ensure_freeze()
    end = run.begin(1, 1200)
    path = out("SEALED_INPUTS")
    if not path.is_file():
        intake, timing = draw("sealed", 899, end, plan["generation_cap"])
        locked()
        run.checkpoint("SEALED_INPUTS", status="LOCKED_BEFORE_SEARCH", **intake,
                       generation=timing, preregistration_commit=confirm(out("PREREGISTRATION")))
    locked()
    commit = publish("Seal four 899-letter puzzle plants and two shuffles", path)
    assert awake() < end
    run.checkpoint("STAGE1", status="PUSHED", commit=commit)


def timing(row):
    return {k: row[k] for k in ("awake_seconds", "cpu_seconds", "cap_awake_seconds", "watchdog",
                               "peak_rss_bytes", "log") if k in row}


def search_receipt(row):
    if row is None:
        return dict(status="UNRUN")
    return {k: row[k] for k in ("status", "raw", "lower_bound", "scope", "replay",
                               "independent_replay") if k in row} | dict(timing=timing(row["timing"]))


def plant(tag, pair, caps, end):
    selected = frozen.select(tag, pair, end)
    assert selected["proposal"] and selected["complete"] and len(selected["scores"]) == 16
    for item in selected["scores"]:
        trial = item["timing"]
        assert trial["cap_awake_seconds"] == caps["proposal"]
        assert trial["returncode"] == 0 or trial["watchdog"] == "time", trial
    selected = v2.handoff(tag, pair, selected, end)
    selected = v3.rename(tag, pair, selected, end)
    for name, cap in (("handoff", 60), ("name_step", 180)):
        item = selected[name]
        assert item["status"] != "ERROR", item
        if "timing" in item:
            assert item["timing"]["cap_awake_seconds"] == cap
    candidate = v2.primary_and_repair(tag, pair, selected, caps, end)
    assert candidate["primary"]["timing"]["cap_awake_seconds"] == caps["engine"]
    if "repair" in candidate:
        assert candidate["repair"]["timing"]["cap_awake_seconds"] == caps["repair"]
        assert candidate["repair"]["status"] != "ERROR", candidate["repair"]
    # Retain the full candidate menu and every start locally. Publish only receipts and hashes.
    local = run.output(tag + ".decision")
    write(local, candidate)
    compact = {k: selected[k] for k in ("proposal", "first", "index", "prefix_hits", "complete")}
    compact["scores"] = [score | dict(timing=timing(score["timing"])) for score in selected["scores"]]
    for name in ("handoff", "name_step"):
        compact[name] = {k: v for k, v in selected[name].items() if k != "starts"}
    return dict(selection=compact, primary=search_receipt(candidate["primary"]),
                repair=search_receipt(candidate.get("repair")), local_decision=pin(local))


def shuffle(label, mode, rung, pairs, selection, caps, end):
    plant_tag = goal(label[:2] + "0", mode, rung)
    case = v2.matched_shuffle(plant_tag, pairs, selection, caps["shuffle"], end)
    local = run.output(goal(label, mode, rung) + ".decision")
    write(local, case)
    return search_receipt(case) | dict(local_decision=pin(local))


def decide(label, mode, rung, pairs, prior, caps, end):
    tag = goal(label, mode, rung)
    if label.endswith("-shuffle"):
        return shuffle(label, mode, rung, pairs, prior[label[:2] + "0"]["selection"], caps, end)
    return plant(tag, pairs[tag], caps, end)


def decision_path(label):
    return out("DECISION_" + label.upper().replace("-", "_"))


def elapsed_cpu():
    records = [read(path) for path in sorted(run.TMP.glob("*.timing.json"))]
    assert records and all(row["reaped"] for row in records)
    return dict(worker_count=len(records), worker_cpu_seconds=round(sum(row["cpu_seconds"] for row in records), 3),
                peak_rss_bytes=max(row["peak_rss_bytes"] for row in records),
                max_sampled_threads=max(row["peak_sampled_threads"] for row in records),
                minimum_free_bytes=min(row["free_bytes_before"] for row in records))


def continuation(remaining, pushed, why):
    return run.checkpoint(
        "SESSION1", status="CONTINUATION_REQUIRED", remaining=remaining,
        pushed=pushed, reason=why, reserve_awake_seconds=run.RESERVE, grading="SEALED",
        **elapsed_cpu(),
        resume_commands=[
            'export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"',
            "python -B scripts/s57_1725_panel.py resume",
            "python -B scripts/s57_1725_panel.py grade",
        ])


def solve():
    plan = ensure_freeze()
    confirm(out("SEALED_INPUTS"))
    locked()
    end = run.hard_end() - run.RESERVE
    label_start = "STAGE2_RESUME_START" if out("RESUME_START").exists() else "STAGE2_START"
    if not out(label_start).exists():
        free = free_disk()
        run.checkpoint(label_start, status="RUNNING", search_deadline_awake=end, free_bytes=free,
                       forecast_awake_seconds=plan["forecast"]["panel"])
    intake = read(out("SEALED_INPUTS"))
    pairs = {tag: run.pair_of(spec) for tag, spec in intake["inputs"].items()}
    os.environ["S57_1725_CLOSED_ANSWERS"] = os.pathsep.join(map(str, seal_paths()))
    cases, pushed = {}, {}
    for index, label in enumerate(ORDER):
        path = decision_path(label)
        if path.is_file():
            receipt = read(path)
        else:
            free_disk()
            required = plan["case_launch_bounds"][label]
            if end - awake() < required:
                continuation(list(ORDER[index:]), pushed,
                             f"{label} needs {required} awake seconds for its full allocations and "
                             f"publication margin. {end - awake():.1f} remain before reserve.")
                return
            run.checkpoint("CASE_START", status="RUNNING", case=label, full_allocation_bound=required)
            began = awake()
            case = decide(label, "sealed", 899, pairs, cases, plan["caps"], end)
            receipt = run.checkpoint(path.stem, status="BLIND_DECISION", label=label,
                                     tag=goal(label), case=case, case_awake_seconds=round(awake()-began, 3))
        pushed[label] = publish(f"Seal the 899-letter puzzle decision for {label.upper()}", path)
        cases[label] = receipt["case"]
    run.checkpoint("STAGE2", status="SIX_DECISIONS_PUSHED", commits=pushed, **elapsed_cpu())


def diagnose(packet, answer, case):
    from lp1722_pair import row_details
    from ss1686_moves import prefix_hits

    guess = read(run.file_of(case["selection"]["proposal"]))
    info = row_details(packet, answer, guess)
    info["names_fixed_hits"] = prefix_hits(packet, dict(T=guess["T"], q=answer["q"]))
    info["rows_fixed_hits"] = prefix_hits(packet, dict(T=answer["T"], q=guess["q"]))
    info["both_fixed_hits"] = prefix_hits(packet, answer)
    expected = sum(x is not None for body in packet["crib"] for x in body)
    assert info["both_fixed_hits"] == expected
    assert info["supplied_hits"] == case["selection"]["prefix_hits"]
    return info


def assess(intake, cases, mode, rung):
    plants, shuffles = {}, {}
    for label, row in cases.items():
        if label.endswith("-shuffle"):
            assert row["status"] in ("PROVED_KEYLESS", "TIME_CAP", "LEGAL_KEY")
            assert row["timing"]["cap_awake_seconds"] == run.bind()["shuffle"]
            shuffles[label] = row["status"]
            continue
        tag = goal(label, mode, rung)
        packet = read(run.pair_of(intake["inputs"][tag])[0])
        answer = read(run.file_of(intake["commitments"][tag]))
        grade = baseline.grade_case(row, packet, answer)
        grade.update(primary=row["primary"]["status"], repair=row["repair"]["status"],
                     proposal_hits=row["selection"]["prefix_hits"])
        if mode == "opened" or not grade["qualifying"]:
            grade["diagnosis"] = diagnose(packet, answer, row)
        plants[label] = grade
    counts = Counter(shuffles.values())
    return dict(plants=plants, shuffles=shuffles,
                qualifying=sum(grade["qualifying"] for grade in plants.values()),
                exhausted_shuffles=counts["PROVED_KEYLESS"], capped_shuffles=counts["TIME_CAP"],
                shuffle_keys=counts["LEGAL_KEY"])


def grade():
    plan = ensure_freeze()
    if not all(decision_path(label).is_file() for label in ORDER):
        print("Panel remains sealed until all six decisions are published.", flush=True)
        return
    commits = {label: confirm(decision_path(label)) for label in ORDER}
    assert read(out("STAGE2"))["commits"] == commits
    confirm(out("SEALED_INPUTS"))
    run.begin(3, run.HARD)
    cases = {label: read(decision_path(label))["case"] for label in ORDER}
    for row in cases.values():
        verify(row["local_decision"])
    # Publication and all witness pins are checked before unlocking inputs.
    seal_paths()[0].chmod(0o700)
    seal_paths()[1].chmod(0o700)
    stats = assess(read(out("SEALED_INPUTS")), cases, "sealed", 899)
    passed = stats["qualifying"] >= plan["pass_rule"]["qualifying_plants"] and not stats["shuffle_keys"]
    run.checkpoint("STAGE3", status="PASS" if passed else "MISS", decision_commits=commits,
                   supplied_letter_frontier=899 if passed else 960, **stats, **elapsed_cpu())


def optional():
    if out("STAGE4").is_file() or not out("STAGE3").is_file():
        return
    plan = ensure_freeze()
    end = run.begin(4, run.HARD) - run.RESERVE
    caps = plan["caps"]
    observed = max(read(decision_path(label))["case_awake_seconds"] for label in ("en0", "en1"))
    expected = max(plan["forecast"]["en"], observed * 1.05) + OPTIONAL_GENERATION + caps["shuffle"]
    hard_bound = OPTIONAL_GENERATION + sum(single_case_limit(label, caps) for label in ("en0", "en-shuffle")) + 5
    available = end - awake()
    if available < max(expected, hard_bound):
        run.checkpoint("STAGE4", status="UNRUN_TIME_LIMIT", measured_forecast=round(expected, 3),
                       available_before_reserve=round(available, 3), full_allocation_bound=hard_bound)
        return
    os.environ.pop("S57_1725_CLOSED_ANSWERS", None)
    intake, generation = draw("opened", 840, end, OPTIONAL_GENERATION)
    pairs = {tag: run.pair_of(record) for tag, record in intake["inputs"].items()}
    cases = {}
    for label in ("en0", "en-shuffle"):
        free_disk()
        assert end - awake() >= single_case_limit(label, caps)
        cases[label] = decide(label, "opened", 840, pairs, cases, caps, end)
    run.checkpoint("STAGE4", status="OPENED_REPORT_ONLY", generation=generation, inputs=intake,
                   cases=cases, **assess(intake, cases, "opened", 840))


def resume():
    assert read(out("SESSION1"))["status"] == "CONTINUATION_REQUIRED"
    if not out("RESUME_START").exists():
        from ft1578_runtime import utc

        write(out("RESUME_START"), dict(start_utc=utc(), start_awake=awake(), hard_awake_seconds=run.HARD))
    solve()


if __name__ == "__main__":
    run.initialize()
    commands = dict(freeze=preregister, draw=draw_sealed, solve=solve, grade=grade,
                    optional=optional, resume=resume)
    for command in sys.argv[1:]:
        commands[command]()
