"""Freeze, draw and run the sealed 840-letter 83-card puzzle panel."""
from math import ceil
import os
from pathlib import Path
import secrets
import stat
import sys
import time

from fp1737_checks import CUTOFF, OUT as OPENED, pre_read
from fp1737_opened import CUTS, STARTS, make_case, make_shuffle, oracle
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, write
from ji1728_run import choose, legacy_cap
from s83_1739_calibrate import check_work, collect, started
from s83_1739_checks import OUT, RESERVE, WORK, checkpoint, deadline
from s83_1739_work import configure, proposal_inputs, proposal_signature
from se1731_grade import open_answer
from se1731_panel import PROTOCOL, checked, confirm_pushed, git, publish
import sh1723_run as frozen

ORDER = ("en0", "fi0", "en-shuffle", "fi-shuffle", "en1", "fi1")
PLANTS = ("en0", "fi0", "en1", "fi1")
MATCH = {"en-shuffle": "en0", "fi-shuffle": "fi0"}
RULE = OUT / "V4W_FREEZE.json"
INTAKE = OUT / "SEALED_INPUTS.json"
SEED_FILE = WORK / "evaluator/draw-seeds.json"
SOURCE_DIR = ROOT / "results/near_class_recovery_gate_20261025/generated/sources"
SOURCES = {
    "en0": ROOT / "generated/sealed57_1709/assets/ws1709_en0-book.txt",
    "en1": ROOT / "generated/sealed57_1709/assets/ws1709_en1-book.txt",
    "fi0": SOURCE_DIR / "pg13691.txt",
    "fi1": SOURCE_DIR / "pg36190.txt",
}
SESSION2_LIMIT = 14400


def freeze():
    from sd1716_packets import source_info

    if RULE.exists():
        return read(RULE), confirm_pushed(RULE)
    stage = read(OUT / "STAGE1.json")
    verified = read(OUT / "WORK_VERIFY.json")
    passed = stage["status"] == "PASS" and verified and verified["status"] == "PASS"
    cut = OPENED / "PREREAD_CUTOFF.json"
    confirm_pushed(cut, "f0b4bbf56")
    assert read(cut)["cutoff"] == CUTOFF == 30
    assert frozen.READ_CPU == 1500
    assert len(STARTS) == 19
    # The predecessor studies used the two distinct training books in the v4
    # protocol or the two distinct opened books in step 1737.
    predecessor = {spec["sha256"] for spec in read(PROTOCOL)["draw"]["source_pins"].values()}
    predecessor.update(row["source"]["sha256"] for row in read(OPENED / "OPENED_RULE.json")["source_pins"].values())
    books = {tag: source_info(path)[1] for tag, path in SOURCES.items()}
    assert len({book["normalized_sha256"] for book in books.values()}) == 4
    assert {book["source"]["sha256"] for book in books.values()}.isdisjoint(predecessor)

    revision = git("rev-parse", "HEAD").stdout.decode().strip()
    files = [*sorted((ROOT / "scripts").glob("s83_1739_*")), OUT / "STAGE0.json",
             OUT / "STAGE1.json", OUT / "START.json"]
    if verified:
        files.append(OUT / "WORK_VERIFY.json")
    for path in files:
        confirm_pushed(path, revision)
    if passed:
        controls = [stage["selections"][tag] for tag in ("en840", "fi840")]
        cpu = ceil(max(row["work_cpu_s"] for row in controls))
        rate = max(row["work_awake_s"] / row["work_cpu_s"] for row in controls)
        workers, runs = 2, 4
        # Start 18 waits for start 17. The last long fallback start can leave a
        # worker idle and is charged again in the conservative elapsed forecast.
        longest = max(row["native"]["timing"]["cpu_seconds"] for row in stage["comparisons"].values())
        elapsed = ceil((cpu / workers + longest) * rate)
    else:
        cpu, rate, workers, runs = 2242, 1.3, 1, 6
        elapsed = ceil(cpu * rate)
    read_elapsed = ceil(frozen.READ_CPU * max(1.2, rate))
    full_forecast = runs * elapsed + len(ORDER) * read_elapsed + RESERVE
    available = deadline() - awake()
    rule = checkpoint(
        "V4W_FREEZE", status="FROZEN_BEFORE_DRAW", mode="native-work" if passed else "benchmark",
        v4w_checks="PASS" if passed else "DID_NOT_PASS", code_revision=revision, code=[pin(path) for path in files],
        archived_comparison=pin(OUT / "STAGE1.json"), inherited_protocol=pin(PROTOCOL),
        generator=pin(ROOT / "scripts/sd1716_packets.py"), books=books,
        geometry=read(PROTOCOL)["framing"]["geometry"], order=ORDER, cuts=CUTS, cards=83,
        positions=1027, start_order=STARTS, pre_read_cutoff=pin(cut), cutoff_use="Report only",
        work_counts=dict(bridge_sweeps={"16": 6, "17": 8}, tree_iterations={"16": [12, 16, 20, 28],
                         "17": [22, 54], "18": [24, 24, 24, 24]}, polishing_row_sweeps_max=6,
                         polishing_horizons=[30, 60, 95, 135, 135, 135], stop_on_no_changes=True,
                         iterations_per_legacy_start_1_to_15=160, start_0_restarts=3,
                         start_0_iterations_per_restart=160, all_scheduled_starts=19,
                         nominal_total_loop_iterations=3128, shared_cap="Run all 19 entries of this fixed vector",
                         clocks="Telemetry only for work proposals") if passed else None,
        stock_caps=None if passed else dict(shared_cpu=2242, each_legacy_max=420, joint=95, continuation=125),
        reuse=dict(enabled=passed, applies_to=MATCH if passed else {},
                   input_rule="Match sizes and SHA-256 hashes for the complete canonical proposer packet and exact root bytes.",
                   projection="Use the frozen schema and replace only ciphertext positions with no supplied letter by zero.",
                   dependencies="Both use the same pinned executable, schedule, assets and deterministic continuation from start 17.",
                   reading="The shuffle reader always receives its own full packet and its own read budget."),
        reader=dict(cpu_seconds=1500, phases=frozen.PHASE_CAPS, memory_limit_bytes=5 << 30,
                    ranked_memory_limit_bytes=9 << 29,
                    shuffle_rule="Spend the full allowance or reach a terminal legal key or proof. "
                                 "Allow the inherited 0.05 CPU-second residual threshold."),
        qualification=dict(required_plants=3, plant_total=4, required_correct=1007, exact_messages=9,
                           require_both_shuffles_keyless=True),
        forecast=dict(proposal_runs=runs, proposal_cpu_per_case=cpu, proposal_elapsed_per_case=elapsed,
                      reader_full_elapsed_per_case=read_elapsed, workers=workers,
                      expected_worst_all_read_caps_awake_s=full_forecast,
                      remaining_awake_s=round(available, 3), planned_session_split=full_forecast > available),
        session_rule=dict(max_sessions=2, session2_hard_awake_s=SESSION2_LIMIT, reserve_awake_s=RESERVE,
                          rule="Use the already published order, inputs and budgets. Checkpoint and push any handoff. "
                               "Resume only the first unresolved case and later cases. "
                               "Grade only after all six ordered decisions are pushed."))
    return rule, publish("Freeze the 83-card 840-letter proposal and sealed reading protocol", [RULE])[RULE.name]


def draw(rule, rule_commit, reproduce=False):
    from ji1728_fresh import export
    from nj1606_common import check_packet

    if INTAKE.exists() and not reproduce:
        return read(INTAKE), confirm_pushed(INTAKE)
    end = awake() + 300 if reproduce else deadline() - RESERVE
    assert confirm_pushed(RULE) == rule_commit and awake() < end
    free_disk()
    if not reproduce:
        checkpoint("STAGE2_START", status="DRAWING", freeze_commit=rule_commit,
                   free_bytes=free_disk(), answer_reopens=0)
    current = read(INTAKE) if reproduce else None
    solver = WORK / ("regenerated" if reproduce else "solver")
    solver.mkdir(parents=True, exist_ok=True)
    evaluator = WORK / "regenerated-evaluator" if reproduce else SEED_FILE.parent
    evaluator.mkdir(mode=0o700, exist_ok=True)
    seeds = open_answer(current["private_seed_commitment"]) if reproduce else {
        tag: [secrets.randbits(63), secrets.randbits(64)] if tag in PLANTS else secrets.randbits(64)
        for tag in ORDER}
    if not reproduce:
        assert not SEED_FILE.exists()
        write(SEED_FILE, seeds)
        seed_pin = pin(SEED_FILE)
        SEED_FILE.chmod(0)
    inputs, answers, changed = {}, {}, {}

    def export_pair(tag, packet):
        check_packet(packet, 83)
        assert tuple(sum(x is not None for x in body) for body in packet["crib"]) == CUTS
        pair = export(tag, packet, solver)
        result = dict(zip(("packet", "root"), map(pin, pair), strict=True))
        if rule["reuse"]["enabled"]:
            masked = proposal_inputs(pair, solver / f"{tag}.prefix.packet.json")
            result.update(proposal_packet=pin(masked[0]), proposal_signature=proposal_signature(masked))
        inputs[tag] = result

    for tag in PLANTS:
        assert awake() < end
        source = checked(rule["books"][tag]["source"])
        packet, key = make_case(tag, source, seeds[tag])
        export_pair(tag, packet)
        destination = evaluator / f"{tag}.answer.json"
        assert not destination.exists()
        write(destination, key)
        answers[tag] = pin(destination)
        destination.chmod(0)
        for label, match in MATCH.items():
            if match == tag:
                null, changed[label] = make_shuffle(packet, seeds[label])
                export_pair(label, null)
        del key
    frozen.lock_check(answers)
    assert set(inputs) == set(ORDER)
    if reproduce:
        for tag in ORDER:
            for k in inputs[tag]:
                if k != "proposal_signature":
                    assert inputs[tag][k]["sha256"] == current["inputs"][tag][k]["sha256"]
        assert all(answers[t]["sha256"] == current["answer_commitments"][t]["sha256"] for t in PLANTS)
        return current, confirm_pushed(INTAKE)
    assert stat.S_IMODE(SEED_FILE.stat().st_mode) == 0 and not os.access(SEED_FILE, os.R_OK)
    intake = checkpoint("SEALED_INPUTS", status="SEALED_BEFORE_ANY_SEARCH", freeze_commit=rule_commit,
                        order=ORDER, inputs=inputs, answer_commitments=answers, private_seed_commitment=seed_pin,
                        shuffle_changed_cells=changed,
                        proposal_work=rule["work_counts"], fallback_budget=rule["stock_caps"],
                        reader=rule["reader"], qualification=rule["qualification"],
                        solver_runs=0, evaluator_answer_reopens=0)
    commit = publish("Seal the six 83-card 840-letter packets and answer hashes",
                     [INTAKE, OUT / "STAGE2_START.json"])[INTAKE.name]
    return intake, commit


class Panel:
    def __init__(self, rule, intake, intake_commit, session):
        self.rule = rule
        self.intake = intake
        self.intake_commit = intake_commit
        self.session = session
        self.work = rule["mode"] == "native-work"
        self.directory = WORK / "workers"
        self.end = session_deadline(session) - RESERVE
        configure(self.directory, self.end)
        self.schedule = read(frozen.SCHEDULE)["starts"]

    def propose(self, tag, pair, signature):
        chosen_path = OUT / f"PROPOSALS_{tag}.json"
        if chosen_path.exists():
            return read(chosen_path)
        match = MATCH.get(tag)
        if self.work and match:
            source = OUT / f"PROPOSALS_{match}.json"
            commit = confirm_pushed(source)
            archived = read(source)
            if signature == archived["input_signature"]:
                selection = archived["selection"]
                checked(selection["proposal"])
                checked(selection["soft"])
                return checkpoint(chosen_path.stem, status="REUSED", case=tag, source_case=match,
                                  input_signature=signature, source_proposals_commit=commit,
                                  selection=selection, cpu_seconds=0, starts=[])
        progress = self.directory / f"{tag}.starts.json"
        interrupted = self.directory / f"{tag}.interrupted.json"
        rows = read(progress) or []
        active = {}

        def save_interruption(index, timing):
            write(interrupted, (read(interrupted) or []) + [dict(index=index, **timing)])

        try:
            while awake() < self.end:
                for index, job in list(active.items()):
                    row = collect(job, self.end)
                    if row is None:
                        continue
                    del active[index]
                    if row["timing"]["status"] == "SESSION_LIMIT":
                        save_interruption(index, row["timing"])
                        continue
                    if self.work:
                        check_work(row, self.schedule)
                    rows.append(row)
                    write(progress, rows)
                    print(tag, "start", index, row["timing"]["status"], row.get("hits"),
                          row["timing"]["cpu_seconds"], flush=True)
                if awake() >= self.end:
                    break
                for index in STARTS:
                    if index in active or any(row["index"] == index for row in rows):
                        continue
                    if index == 18 and not any(row["index"] == 17 for row in rows):
                        break
                    if len(active) >= (2 if self.work else 1):
                        break
                    cap = None
                    if not self.work:
                        total = sum(row["timing"]["cpu_seconds"] for row in rows)
                        cap = 95 if index in (16, 17) else 125 if index == 18 else legacy_cap(total, index)
                        if cap <= 0:
                            break
                    active[index] = started(tag, self.rule["mode"], index, pair, rows, self.directory, cap)
                if not active:
                    # Stock's frozen shared allocation can end before the final start.
                    selection = choose(rows)
                    return checkpoint(chosen_path.stem, status="SELECTED", case=tag, input_signature=signature,
                                      selection=selection, starts=sorted(rows, key=lambda row: STARTS.index(row["index"])),
                                      cpu_seconds=round(sum(r["timing"]["cpu_seconds"] for r in rows), 6))
                time.sleep(.5)
        finally:
            for index, job in active.items():
                if job[0].child.returncode is None:
                    save_interruption(index, job[0].poll(True))
        return None

    def run(self):
        votes = {}
        locked = self.intake["answer_commitments"]
        frozen.lock_check(locked)
        assert tuple(self.intake["order"]) == ORDER
        assert confirm_pushed(INTAKE) == self.intake_commit
        for tag in ORDER:
            decision = OUT / f"DECISION_{tag}.json"
            chosen_path = OUT / f"PROPOSALS_{tag}.json"
            if decision.exists():
                votes[tag] = confirm_pushed(decision)
                continue
            if awake() >= self.end:
                break
            specs = self.intake["inputs"][tag]
            pair = tuple(checked(specs[field]) for field in ("packet", "root"))
            input_pair = pair
            signature = None
            if self.work:
                input_pair = checked(specs["proposal_packet"]), pair[1]
                signature = proposal_signature(input_pair)
                assert signature == specs["proposal_signature"]
            selection = self.propose(tag, input_pair, signature)
            if selection is None:
                break
            # Start only if the observed one-core reader allowance fits. Native
            # phase timeouts and the absolute session cutoff remain in force.
            if awake() + self.rule["forecast"]["reader_full_elapsed_per_case"] >= self.end:
                break
            row = selection["selection"]
            report = pre_read(read(pair[0]), read(checked(row["proposal"])))
            result = frozen.read_case(tag, self.session, pair, row)
            if result is None:
                break
            assert result["status"] in {"CERTIFIED", "PROVED_KEYLESS", "TIME_CAP", "MEMORY_CAP"}
            frozen.lock_check(locked)
            checkpoint(decision.stem, case=tag, session=self.session, intake_commit=self.intake_commit,
                       prior_case_commits=votes.copy(), packet=specs["packet"], root=specs["root"],
                       proposal_summary=pin(chosen_path), proposal_cpu_seconds=selection["cpu_seconds"],
                       proposal_reused_from=selection.get("source_case"), selected_start=row["index"],
                       supplied_replay=row["hits"], pre_read=report, read_cpu_budget=1500,
                       evaluator_answer_reopens=0, **result)
            votes[tag] = publish(f"Seal the 83-card 840-letter {tag} puzzle decision",
                                 [chosen_path, decision])[decision.name]
        pending = [tag for tag in ORDER if tag not in votes]
        label = "STAGE2" if self.session == 1 else "SESSION2_STAGE2"
        stage = checkpoint(label, status="HANDOFF" if pending else "ALL_DECISIONS_PUSHED",
                           session=self.session, decision_commits=votes, pending=pending,
                           frozen_inputs_commit=self.intake_commit, evaluator_answer_reopens=0,
                           checkpointed_progress={tag: pin(path) for tag in pending if
                               (path := self.directory / f"{tag}.starts.json").exists()},
                           interrupted_attempts={tag: pin(path) for tag in pending if
                               (path := self.directory / f"{tag}.interrupted.json").exists()},
                           pending_selection={tag: pin(path) for tag in pending if
                               (path := OUT / f"PROPOSALS_{tag}.json").exists()})
        paths = [OUT / f"{label}.json", *(checked(p) for p in stage["pending_selection"].values())]
        if self.session == 2:
            paths.append(OUT / "SESSION2_START.json")
        publish("Checkpoint the sealed 83-card 840-letter panel", paths)
        return not pending


def session_deadline(session):
    if session == 1:
        return deadline()
    start = read(OUT / "SESSION2_START.json")
    return start["start_awake"] + start["hard_awake_seconds"]


def grade(intake, session):
    from nj1606_common import replay
    from se1736_grade import assess

    assert awake() < session_deadline(session)
    git("fetch", "origin", "main")
    commits = {tag: confirm_pushed(OUT / f"DECISION_{tag}.json") for tag in ORDER}
    checkpoint("STAGE3_START", status="ALL_SIX_PUSHED", session=session, decision_commits=commits,
               free_bytes=free_disk())
    cases = {}
    for tag in ORDER:
        row = read(OUT / f"DECISION_{tag}.json")
        assert {key: row[key] for key in ("packet", "root")} == {
            key: intake["inputs"][tag][key] for key in ("packet", "root")}
        assert row["evaluator_answer_reopens"] == 0
        assert row["prior_case_commits"] == {t: commits[t] for t in ORDER[:ORDER.index(tag)]}
        packet = read(checked(row["packet"]))
        key = read(checked(row["witness"])) if row["witness"] else None
        result = {k: row[k] for k in ("status", "proposal_cpu_seconds", "pre_read", "selected_start",
                                      "supplied_replay", "proposal_reused_from", "witness")}
        result["read_cpu_seconds"] = row["cpu_seconds"]
        if key:
            replay(packet, key, "L1249")
        if tag in MATCH:
            full = row["cpu_seconds"] >= 1499.95 or row["status"] == "PROVED_KEYLESS"
            result.update(correct=None, keyless=key is None, full_budget_or_proof=full)
        else:
            answer = open_answer(intake["answer_commitments"][tag])
            replay(packet, answer, "L1249")
            rating = assess(packet, answer, key) if key else dict(qualifies=False, correct=None)
            result.update(rating=rating, correct=rating["correct"])
            if not rating["qualifies"]:
                selected = read(checked(row["proposal_summary"]))["selection"]
                result["oracle"] = oracle(packet, read(checked(selected["proposal"])), answer, checked(selected["soft"]))
        cases[tag] = result
    frozen.lock_check(intake["answer_commitments"])
    qualified = sum(cases[tag]["rating"]["qualifies"] for tag in PLANTS)
    keyless = sum(cases[tag]["keyless"] for tag in MATCH)
    valid = all(cases[tag]["full_budget_or_proof"] for tag in MATCH)
    checkpoint("GRADE", status="PASS" if qualified >= 3 and keyless == 2 and valid else "DID_NOT_PASS",
               session=session, qualified=qualified, keyless=keyless, full_shuffle_allowances=valid,
               cases=cases, decision_commits=commits, evaluator_answer_reopens=4, answers_relocked=True)
    publish("Grade the sealed 83-card 840-letter puzzle panel", [OUT / "STAGE3_START.json", OUT / "GRADE.json"])


def main(action):
    if action == "freeze":
        freeze()
        return
    if action == "regenerate":
        path = OUT / "GRADE.json"
        assert confirm_pushed(path)
        draw(read(RULE), confirm_pushed(RULE), reproduce=True)
        return
    if action in {"run", "resume"}:
        session = 1 if action == "run" else 2
        rule = read(RULE)
        commit = confirm_pushed(RULE)
        for spec in rule["code"]:
            confirm_pushed(checked(spec), rule["code_revision"])
        checked(rule["geometry"])
        checked(rule["generator"])
        checked(rule["pre_read_cutoff"])
        checked(read(OUT / "STAGE0.json")["native_build"])
        if rule["reuse"]["enabled"]:
            checked(read(OUT / "WORK_VERIFY.json")["launcher"])
        if session == 2:
            assert confirm_pushed(OUT / "STAGE2.json")
            handoff = read(OUT / "STAGE2.json")
            assert handoff["status"] == "HANDOFF"
            for spec in (*handoff["checkpointed_progress"].values(), *handoff["pending_selection"].values(),
                         *handoff["interrupted_attempts"].values()):
                checked(spec)
            if not (OUT / "SESSION2_START.json").exists():
                write(OUT / "SESSION2_START.json", dict(start_utc=utc(), start_awake=awake(),
                      hard_awake_seconds=SESSION2_LIMIT, clock="CLOCK_UPTIME_RAW"))
                publish("Start the second sealed 83-card 840-letter session", [OUT / "SESSION2_START.json"])
        intake, intake_commit = draw(rule, commit)
        if Panel(rule, intake, intake_commit, session).run():
            grade(intake, session)
        return
    raise ValueError(action)


if __name__ == "__main__":
    environment(WORK / "tmp")
    interruptible()
    main(sys.argv[1])
