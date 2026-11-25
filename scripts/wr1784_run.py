"""Run the two development misses and the frozen opened W4 practice panel."""

from collections import deque
from hashlib import sha256
import os
from pathlib import Path
import secrets
from subprocess import CalledProcessError
import sys
from time import sleep
from unittest.mock import patch

from ft1578_runtime import GIB, ROOT, awake, pin, read, verify, write
from hw1772_packets import matched_shuffle
from ji1728_run import choose, proposal_row
import lw1780_data as generator
from lw1780_layout import physical
from s83_1739_calibrate import check_work
from s83_1739_work import proposal_inputs, proposal_signature
from se1731_panel import checked, confirm_pushed, git
from sp1710_run import make_first
from ss1686_moves import prefix_hits
from wr1784_checks import archive, derive, draw, grade, stage0_base, truth
from wr1784_repair import (MAX_COMBINATIONS, MAX_ROW_CANDIDATES, MAX_SUPPORT_SETS,
                           PAIR_BRANCH_SECONDS, PAIR_CPU, SINGLE_BRANCH_SECONDS)
from wr1784_runtime import (CUTS, OUT, PRIOR, RESERVE, STARTS, WORK, begin, checkpoint,
                            export_root, extend_launcher, push, remaining, setup, stock, wait, worker)
from sw1777_integrity import good_worker

READER_CPU = 1500
CAP_RESERVE = 9
EXTENDED_CPU = 2400
DEVELOPMENT = ("fi-A", "en1", "en-A-shuffle")
FRESH = ("en-B", "fi-B", "en-B-shuffle")
BOOKS = {
    "en": (34219, "The Enchanted Castle", "E. Nesbit", "English"),
    "fi": (75963, "Kirkonkello", "Maila Talvio", "Finnish"),
}


def reader_job(tag, packet, domains, selection, paths, budget=READER_CPU, phase="reader", *,
               concluded=(), pair_cpu=None):
    source = WORK / "solve" / f"{tag}.reader-input.json"
    details = dict(menus=list(map(str, paths)), reader_cpu=budget, concluded=concluded)
    if pair_cpu is not None:
        details["pair_cpu"] = pair_cpu
    elif budget > READER_CPU:
        details["pair_cpu"] = budget - 350
    write(source, details)
    first = WORK / "solve" / f"{tag}.first.json"
    make_first(read(checked(selection["proposal"])), checked(selection["soft"]), first)
    return exact_job(tag, phase, packet, domains, first, source, budget)


def exact_job(tag, phase, packet, domains, first, source, budget):
    output = WORK / "solve" / f"{tag}.{phase}.json"
    horizon = awake() + min(2 * budget, remaining() - RESERVE)
    cap = budget - CAP_RESERVE
    args = (packet, domains, first, source, output, horizon, os.getpid())
    return worker(tag, phase, cap, args, cpu_ceiling=budget), output


def result(job, output, timing, packet):
    good_worker(timing)
    raw = read(output) or {}
    fallback_path = output.with_suffix(".fallback.json")
    fallback = read(fallback_path) or {}
    terminal = {"LEGAL_KEY", "PROVED_KEYLESS"}
    if fallback.get("status") in terminal and raw.get("status") not in terminal:
        raw = raw | {k: fallback[k] for k in ("status", "key")} | {"method": "inherited exact fallback"}
    key = raw.get("key")
    if key:
        replay = physical(read(packet), key, frozen_law=False)
        witness = output.with_suffix(".key.json")
        write(witness, key)
        status = "CERTIFIED"
    else:
        status = raw.get("status")
        if status not in terminal:
            status = timing["status"] if timing["status"] != "FINISHED" else status
        witness = replay = None
    if status in {None, "ERROR", "SESSION_LIMIT"}:
        raise RuntimeError(f"Reader status {status} from {timing['log']['path']}")
    return dict(status=status, reader_cpu_seconds=timing["cpu_seconds"], timing=timing,
                witness=pin(witness) if witness else None, replay=replay, method=raw.get("method"),
                rows_freed=raw.get("rows_freed"), forced_rows=raw.get("forced_rows", []),
                pair_count=raw.get("pair_count"), events=raw.get("events", []),
                solver=pin(output) if output.exists() else None,
                fallback=pin(fallback_path) if fallback_path.exists() else None,
                full_allowance=(job.cap is not None and timing["status"] == "CPU_CAP"))


def archive_job(tag):
    decision, packet, paths = archive(tag)
    domains = WORK / "inputs" / f"{tag}-sound.root.json"
    timing = None
    if not domains.exists():
        domains, timing = export_root(f"{tag}-sound", packet)
    job, output = reader_job(tag, packet, domains, decision["selection"], paths)
    return job, output, packet, timing


def stage0():
    stage0_base()
    job, output, packet, root_timing = archive_job("en-A")
    decision = result(job, output, wait(job), packet)
    assert decision["status"] == "CERTIFIED"
    certificate = grade(read(packet), read(checked(decision["witness"])), truth("en-A"))
    assert certificate["qualifies"]
    checkpoint("STAGE0", status="PASS", rules=pin(OUT / "RULE_CHECKS.json"),
               old_regression=pin(OUT / "OLD_REGRESSION.json"), en_A=decision,
               new_root_timing=root_timing, certificate=certificate)


def grade_case(tag, packet, decision, answer=None):
    witness = decision["witness"]
    if answer is None:
        return dict(status=("KEY_FOUND" if witness else
                            "SILENT" if decision["full_allowance"] or decision["status"] == "PROVED_KEYLESS"
                            else "UNRESOLVED_CONTROL"), legal_key=bool(witness))
    certificate = grade(packet, read(checked(witness)), answer) if witness else None
    return dict(status="PASS" if certificate and certificate["qualifies"] else "MISS",
                certificate=certificate, correct=certificate["correct"] if certificate else None)


def oracle(tag, packet, answer, selected, paths):
    """Separate the exact supplied-row read from the proposal/menu comparison."""
    from wr1784_rule import bans, row_legal

    if "T" not in answer:
        prior = read(ROOT / "results/sealw4840_1777_20261125/GRADE_en1.json")
        return dict(status="ARCHIVED_SPLIT", menu=prior["oracle"], full_text_reconstructed=True,
                    planted_rows_file_still_locked=True)
    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    known_bans = bans(packet["crib"], packet["ciphertext"], a)
    excluded = [x for x, row in enumerate(answer["T"]) if not row_legal(row, x, sites, n, known_bans[x])]
    used = set(x for body in answer["plaintext"] for x in body[:-1])
    chosen = read(checked(selected["proposal"]))
    seen = set()
    for path in paths:
        stored = read(path)["rankings"]
        seen.update(x for x in used if answer["T"][x] in stored[x])
    menu = dict(wrong_selected=sorted(x for x in used if chosen["T"][x] != answer["T"][x]),
                absent_from_all_menus=sorted(used - seen),
                available_unselected=sorted(x for x in seen if chosen["T"][x] != answer["T"][x]),
                excluded_by_rule=excluded, used=len(used), supplied_agreement=prefix_hits(packet, chosen))
    path = WORK / "inputs" / f"{tag}.oracle.packet.json"
    write(path, packet | dict(names=[], moves=list(enumerate(answer["T"]))))
    domains, root_timing = export_root(f"{tag}.oracle", path)
    first, source = (WORK / "solve" / f"{tag}.oracle.{part}.json" for part in ("first", "sources"))
    write(first, {"guess": {"q": list(range(n)), "T": answer["T"]}})
    write(source, {"menus": [], "reader_cpu": READER_CPU})
    job, output = exact_job(tag, "oracle", path, domains, first, source, min(360, READER_CPU))
    timing = wait(job)
    raw = read(output) or {}
    result = grade(packet, raw["key"], answer) if raw.get("key") else None
    return dict(status=raw.get("status", timing["status"]), method=raw.get("method"), grade=result,
                supplied_reset_names=0, menu=menu, timing=timing, root_timing=root_timing)


def collect_parallel(tags, launch, collect, workers=2):
    """At most two owned children, always reaped before returning or pushing."""
    waiting = deque(tags)
    running = {}
    try:
        while waiting or running:
            while waiting and len(running) < workers:
                tag = waiting.popleft()
                running[tag] = launch(tag)
            for tag, (job, *args) in list(running.items()):
                timing = job.poll()
                if timing is None:
                    continue
                del running[tag]
                collect(tag, job, args, timing)
            if running:
                sleep(.5)
    finally:
        for job, *_ in running.values():
            if job.child.returncode is None:
                job.poll(True)


def stage1():
    begin("STAGE1")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    for tag in DEVELOPMENT:
        if not (WORK / "inputs" / f"{tag}-sound.root.json").exists():
            export_root(f"{tag}-sound", archive(tag)[1])

    def collect(tag, job, args, timing):
        output, packet, _ = args
        receipt = result(job, output, timing, packet)
        checkpoint(f"DEV_{tag}", **receipt, budget=READER_CPU, new_proposal_starts=0)

    collect_parallel([tag for tag in DEVELOPMENT if not (OUT / f"DEV_{tag}.json").exists()],
                     archive_job, collect)
    grades = {}
    for tag in DEVELOPMENT:
        record, packet_path, menus = archive(tag)
        packet = read(packet_path)
        decision = read(OUT / f"DEV_{tag}.json")
        answer = None if tag.endswith("shuffle") else truth(tag)
        grades[tag] = grade_case(tag, packet, decision, answer)
        if grades[tag]["status"] == "MISS":
            grades[tag]["oracle"] = oracle(tag, packet, answer, record["selection"], menus)
    qualifying = sum(row["status"] == "PASS" for row in grades.values())
    silent = grades["en-A-shuffle"]["status"] == "SILENT"
    checkpoint("STAGE1", status="PASS" if qualifying == 2 and silent else "PARTIAL" if qualifying else "STOP",
               developed=qualifying, shuffle_silent=silent, reader_budget_cpu_seconds=READER_CPU, grades=grades,
               decisions={tag: pin(OUT / f"DEV_{tag}.json") for tag in DEVELOPMENT})


def extend_development():
    begin("EXTENSION")
    initial_path = OUT / "STAGE1_INITIAL.json"
    initial = read(initial_path) or read(OUT / "STAGE1.json")
    assert initial["developed"] == 1 and initial["grades"]["en1"]["status"] == "MISS"
    first_en = read(OUT / "DEV_en1.json")
    capped = [e for e in first_en["events"] if e.get("arm") == "two-row-exact" and e["verdict"] == "TIME_CAP"]
    assert capped and first_en["full_allowance"], "No two-row timeout justifies an allowance increase"
    if not initial_path.exists():
        write(initial_path, initial)
    if not (OUT / "EXTENSION_GUARD.json").exists():
        checkpoint("EXTENSION_GUARD", status="BUILT", **extend_launcher())
    extended = ("en1", "en-A-shuffle")

    def launch(tag):
        archived, packet, paths = archive(tag)
        old = read(OUT / f"DEV_{tag}.json")
        reserve = EXTENDED_CPU - old["reader_cpu_seconds"]
        assert reserve > 0
        concluded = sorted({tuple(e["freed"]) for e in old["events"]
                            if e["verdict"] == "UNSAT" and "freed" in e})
        name = tag + "-extended"
        job, output = reader_job(name, packet, WORK / "inputs" / f"{tag}-sound.root.json",
                                 archived["selection"], paths, budget=reserve, concluded=concluded,
                                 pair_cpu=reserve - CAP_RESERVE - 3 if tag == "en1" else 0)
        return job, output, packet, old

    def collect(tag, job, args, timing):
        output, packet, old = args
        data = result(job, output, timing, packet)
        data["extension_cpu_seconds"] = timing["cpu_seconds"]
        data["reader_cpu_seconds"] = round(old["reader_cpu_seconds"] + timing["cpu_seconds"], 6)
        checkpoint(f"EXTENDED_{tag}", **data, original=pin(OUT / f"DEV_{tag}.json"),
                   budget=EXTENDED_CPU, pair_timeout_retried=tag == "en1", new_proposal_starts=0)

    collect_parallel([tag for tag in extended if not (OUT / f"EXTENDED_{tag}.json").exists()],
                     launch, collect, workers=1)
    grades = dict(initial["grades"])
    decisions = dict(initial.get("decisions", {tag: pin(OUT / f"DEV_{tag}.json") for tag in DEVELOPMENT}))
    for tag in extended:
        decision_path = OUT / f"EXTENDED_{tag}.json"
        decision = read(decision_path)
        _, packet, _ = archive(tag)
        updated = grade_case(tag, read(packet), decision, None if tag.endswith("shuffle") else truth(tag))
        if updated["status"] == "MISS" and "oracle" in grades[tag]:
            updated["oracle"] = grades[tag]["oracle"]
        grades[tag] = updated
        decisions[tag] = pin(decision_path)
    qualifying = sum(row["status"] == "PASS" for row in grades.values())
    silent = grades["en-A-shuffle"]["status"] == "SILENT"
    checkpoint("STAGE1", status="PASS" if qualifying == 2 and silent else "PARTIAL",
               developed=qualifying, shuffle_silent=silent, reader_budget_cpu_seconds=EXTENDED_CPU,
               initial=pin(initial_path), extension=pin(OUT / "EXTENSION_GUARD.json"),
               decisions=decisions, grades=grades)


def public_books():
    with patch.multiple(generator, WORK=WORK, BOOKS=BOOKS):
        receipt = generator.books()
    receipt["books"]["fi"]["catalogue_title"] = "Kirkonkellot"
    prior_books = read(PRIOR / "BOOKS.json")["books"]
    for lang, row in receipt["books"].items():
        assert row["id"] != prior_books[lang]["id"]
        assert row["normalized_sha256"] != prior_books[lang]["normalized_sha256"]
    return receipt["books"]


def freeze():
    begin("STAGE2")
    development = read(OUT / "STAGE1.json")
    assert development["developed"] > 0
    books = public_books()
    budget = development["reader_budget_cpu_seconds"]
    seed_path = WORK / "evaluator/opened-seeds.json"
    if not seed_path.exists():
        write(seed_path, {tag: secrets.randbits(128) for tag in FRESH})
        seed_path.chmod(0o600)
    parent = read(PRIOR / "PROTOCOL.json")
    source_files = sorted((ROOT / "scripts").glob("wr1784_*.py"))
    inherited = read(PRIOR / "PINS.json")
    dependencies = {spec["path"]: verify(spec)
                    for spec in (*parent["code"], *inherited["code_pins"].values(),
                                 *inherited["runner"].values(), *inherited["generator"].values())}
    rules = dict(
        row="Identity for symbol 0. Other rows are permutations with at most four moved sites.",
        supplied="An observed pair of distinct glyphs forbids only the same-card arc for the supplied letter pair.",
        hidden="For an unequal glyph pair, forbid the arc only when both letter choices are true.",
        exact_prunes=[
            "Prefix-trie anchors place each observed glyph at its supplied reader.",
            "Reset and move maps are bijections, so each possible placement must retain a perfect matching.",
            "The four-moved-site bound forces all remaining sites to advance once four departures are established.",
            "A fixed row that contradicts supplied observations or root domains invalidates only its branch.",
            "Single-update segment links restrict arcs to slots supported by the same observed glyph.",
            "Forward and backward reachability remove only arcs or positions with no continuation through the supplied reads.",
            "A repeated glyph two steps apart links the two arcs through its common intermediate slot.",
            "The exact SAT search rejects candidate keys with a fully observed mismatch through its causal route."
        ],
        ordering="After single-row checks, prefer pairs with exactly one missing compatible stored alternative "
                 "and one present unselected alternative, then pairs with neither, then pairs with two. "
                 "Within a group use root-conflicting cells, supplied-divergence counts, margin, then row IDs. "
                 "Check bounded complete W4 domains plus stored rows for small products, try a prefix-forced row "
                 "within up to 24 three-row scopes, then run exact pair SAT and inherited exact fallback.",
        bounds=dict(pair_cpu=budget-350 if budget > READER_CPU else PAIR_CPU,
                    pair_branch_awake_seconds=PAIR_BRANCH_SECONDS,
                    single_branch_awake_seconds=SINGLE_BRANCH_SECONDS, finite_support_sets=MAX_SUPPORT_SETS,
                    finite_candidates_per_row=MAX_ROW_CANDIDATES, finite_product=MAX_COMBINATIONS))
    path = OUT / "FREEZE.json"
    checkpoint("FREEZE", status="FROZEN_BEFORE_FRESH_DRAW", solver="wr1784", family="83-card W4 supplied layout",
               before_any_fresh_draw=True, code=[pin(p) for p in source_files],
               inherited=pin(PRIOR / "PINS.json"), inherited_code=list(dependencies.values()),
               assets=pin(OUT / "ASSETS.json"), sources=books, framing=pin(generator.FRAME),
               stage0=pin(OUT / "STAGE0.json"), development=pin(OUT / "STAGE1.json"),
               proposer_check=pin(OUT / "PROPOSAL_CHECK.json"),
               sealed_opened_seed_commitment=pin(seed_path), seed_namespace="W4REPAIR_1784",
               known_letters=sum(CUTS), total_letters=1027, cuts=CUTS, start_order=STARTS,
               proposal_work=parent["work_counts"], selection="Most supplied hits, then lowest loss, then start ID.",
               reader_budget_cpu_seconds=budget, timer_reserve_cpu_seconds=CAP_RESERVE,
               cpu_accounting="The launcher timer reserves 9 CPU seconds and the parent stops at "
                              "charged CPU within 1 second of the case allowance.",
               extension_guard=development.get("extension"),
               workers=2, disk_floor_bytes=6 * GIB, child_footprint_bytes=5 * GIB, rule=rules,
               draw="First whole W4 deck with zero actual adjacent doubles in 64 attempts, 1775 non-adjacent sites.",
               null="Matched 1777 within-message shuffle of English hidden-tail glyphs, same prefix and full reader cap.",
               grading="At least 1007 correct with a physical nine-message legal replay and every difference equivalent.",
               fresh_order=FRESH, scope="Synthetic practice with supplied sites.",
               outcome_a="Commit four independently seeded packets and two matched shuffles using the frozen books. "
                         "Keep the seed file and answers locked locally.")
    files = [path, *source_files, WORK / ".gitignore"]
    files.extend(p for p in sorted(OUT.glob("*.json")) if p != path)
    revision = push("Freeze the sound W4 reader and two-row repair", files)
    assert confirm_pushed(path) == revision
    return checkpoint("STAGE2", status="PUSHED_BEFORE_FRESH_DRAW", freeze_commit=revision)


def intake(protocol):
    path = OUT / "FREEZE.json"
    revision = confirm_pushed(path)
    assert read(OUT / "STAGE2.json")["freeze_commit"] == revision
    for spec in (*protocol["code"], *protocol["inherited_code"]):
        verify(spec)
    assets = read(checked(protocol["assets"]))
    for spec in (*assets["inherited"], *assets["built"]):
        verify(spec)
    if protocol["extension_guard"]:
        guard = read(checked(protocol["extension_guard"]))
        verify(guard["source"])
        verify(guard["launcher"])
    seeds = read(checked(protocol["sealed_opened_seed_commitment"]))
    model = generator.practice(protocol["sources"])
    packets, answers, draw_stats = {}, {}, {}
    for tag in FRESH[:2]:
        packet, answer, draw_receipt = draw(model, protocol["sources"][tag[:2]], seeds[tag])
        packets[tag] = packet
        draw_stats[tag] = {"doubles": draw_receipt["stats"]["doubles"],
                           "attempts": draw_receipt["attempts"], "sites": draw_receipt["sites"]}
        dest = WORK / "evaluator" / f"{tag}.answer.json"
        write(dest, answer)
        answers[tag] = pin(dest)
        dest.chmod(0)
        assert not os.access(dest, os.R_OK)
        del answer
        if tag == "en-B":
            packets[FRESH[2]], evidence = matched_shuffle(packet, CUTS, derive(seeds[FRESH[2]], "shuffle"))
            evidence.pop("seed", None)
            draw_stats[FRESH[2]] = evidence
    inputs = {}
    for tag, packet in packets.items():
        dest = WORK / "inputs" / f"{tag}.packet.json"
        write(dest, packet)
        domains, timing = export_root(tag, dest)
        prefix, _ = proposal_inputs((dest, domains), WORK / "inputs" / f"{tag}.prefix.packet.json")
        inputs[tag] = dict(packet=pin(dest), domains=pin(domains), prefix=pin(prefix), timing=timing,
                           signature=proposal_signature((prefix, domains)))
    assert inputs["en-B"]["signature"] == inputs[FRESH[2]]["signature"]
    receipt = checkpoint("INTAKE", status="DRAWN_UNDER_PUSHED_FREEZE", freeze_commit=revision,
                         inputs=inputs, evaluator_commitments=answers, draw=draw_stats)
    push("Pin the fresh W4 practice packets", [OUT / "STAGE2.json", OUT / "STAGE3_START.json", OUT / "INTAKE.json"])
    return receipt


def proposals(inputs, *, tags=FRESH[:2], order=STARTS, state_name="fresh-proposals"):
    schedule = read(stock.frozen.SCHEDULE)["starts"]
    current = WORK / "solve" / f"{state_name}.json"
    rows = read(current) or {tag: {} for tag in tags}
    for index in order:
        def launch(tag):
            entry = inputs[tag]
            output = WORK / "solve" / f"{tag}.start{index:02}.json"
            base = ()
            if index == 18:
                base = checked(rows[tag]["17"]["proposal"]), checked(rows[tag]["17"]["soft"])
            args = (checked(entry["prefix"]), checked(entry["domains"]), output, index, *base)
            return worker(output.stem, "proposal", None, args), output

        def collect(tag, job, args, timing):
            good_worker(timing)
            output, = args
            row = proposal_row(checked(inputs[tag]["prefix"]), output, index, timing)
            trace = output.with_suffix(".trace.json")
            if trace.exists():
                row["trace"] = pin(trace)
            check_work(row, schedule)
            rows[tag][str(index)] = row
            write(current, rows)
            print(tag, "start", index, "hits", row["hits"], "CPU", timing["cpu_seconds"], flush=True)

        collect_parallel([tag for tag in tags if str(index) not in rows[tag]], launch, collect)
    return rows


def proposal_check():
    """Run each distinct proposer path on a Stage 0 control before the fresh draw."""
    begin("PROPOSAL_CHECK")
    tag = "round-trip-en"
    packet = WORK / "inputs" / f"{tag}.json"
    root, timing = export_root(tag, packet)
    prefix, _ = proposal_inputs((packet, root), WORK / "inputs" / f"{tag}.prefix.packet.json")
    tested = (16, 17, 18, 13, 0)
    data = {tag: dict(prefix=pin(prefix), domains=pin(root))}
    rows = proposals(data, tags=(tag,), order=tested, state_name="control-proposals")
    checkpoint("PROPOSAL_CHECK", status="PASS", source="Stage 0 natural-zero non-adjacent English control",
               checked_indices=tested, timings={idx: row["timing"]["cpu_seconds"]
                                                for idx, row in rows[tag].items()},
               tested_proposals={idx: row["proposal"] for idx, row in rows[tag].items()}, root_timing=timing)


def stage3():
    begin("STAGE3")
    protocol = read(OUT / "FREEZE.json")
    opened = read(OUT / "INTAKE.json") or intake(protocol)
    assert confirm_pushed(OUT / "INTAKE.json")
    inputs = opened["inputs"]
    budget = protocol["reader_budget_cpu_seconds"]
    rows = proposals(inputs)
    decisions = {}
    receipt_paths = []

    def source(tag):
        return rows[tag.removesuffix("-shuffle")]

    def launch(tag):
        row = inputs[tag]
        packet = checked(row["packet"])
        stored = source(tag)
        selection = choose(stored.values())
        paths = [checked(stored[str(i)]["proposal"]) for i in STARTS]
        return (*reader_job(tag, packet, checked(row["domains"]), selection, paths, budget), packet, selection)

    def collect(tag, job, args, timing):
        output, packet, selection = args
        receipt = result(job, output, timing, packet)
        decisions[tag] = checkpoint(f"DECISION_{tag}", **receipt, packet=pin(packet), selection=selection,
                                    budget=budget, fixed_starts_completed=len(source(tag)),
                                    proposal_cpu_seconds=0 if tag.endswith("shuffle") else
                                    round(sum(r["timing"]["cpu_seconds"] for r in source(tag).values()), 6),
                                    freeze_commit=opened["freeze_commit"], answers_opened=0)
        receipt_paths.append(OUT / f"DECISION_{tag}.json")

    pending = []
    for tag in FRESH:
        path = OUT / f"DECISION_{tag}.json"
        if path.exists():
            decisions[tag] = read(path)
            receipt_paths.append(path)
        else:
            pending.append(tag)
    collect_parallel(pending, launch, collect)
    for path in receipt_paths:
        try:
            confirm_pushed(path)
        except (AssertionError, CalledProcessError):
            if not git("status", "--porcelain", "--", str(path)).stdout:
                git("pull", "--rebase", "origin", "main")
                git("push", "origin", "main")
            else:
                push(f"Publish W4 practice decision for {path.stem.removeprefix('DECISION_')}", [path])
            confirm_pushed(path)
    commits = {tag: confirm_pushed(OUT / f"DECISION_{tag}.json") for tag in FRESH}
    from sw1777_grade import reveal

    answers = {tag: reveal(spec) for tag, spec in opened["evaluator_commitments"].items()}
    grades = {}
    for tag in FRESH:
        decision = decisions[tag]
        packet = read(checked(decision["packet"]))
        answer = answers.get(tag)
        grades[tag] = grade_case(tag, packet, decision, answer)
    qualified = sum(g["status"] == "PASS" for g in grades.values())
    silent = grades[FRESH[2]]["status"] == "SILENT"
    outcome = ["C", "B", "A" if silent else "CONTROL_FAILURE"][qualified]
    if outcome == "B":
        for tag in FRESH[:2]:
            if grades[tag]["status"] == "MISS":
                answer = answers[tag]
                grades[tag]["oracle"] = oracle(tag, read(checked(inputs[tag]["packet"])), answer,
                                              decisions[tag]["selection"],
                                              [checked(r["proposal"]) for r in source(tag).values()])
    checkpoint("STAGE3", status="COMPLETE", outcome=outcome, qualifying=qualified, shuffle_silent=silent,
               grades=grades, decision_commits=commits)
    push("Grade the fresh W4 practice decisions", [OUT / "STAGE3.json"])
    if outcome == "A":
        seal(protocol, opened["freeze_commit"])


def seal(protocol, freeze_commit):
    begin("SEAL")
    model = generator.practice(protocol["sources"])
    seeds, commitments = {}, {}
    for language in ("en", "fi"):
        tag = f"sealed-{language}"
        for index in range(2):
            label = tag + str(index)
            seeds[label] = secrets.randbits(128)
            packet, answer, _ = draw(model, protocol["sources"][language], seeds[label])
            path = WORK / "inputs" / f"{label}.packet.json"
            write(path, packet)
            commitments[label] = pin(path)
            locked = WORK / "evaluator" / f"{label}.answer.json"
            write(locked, answer)
            locked.chmod(0)
            assert not os.access(locked, os.R_OK)
            del answer
            if index == 0:
                label = tag + "-shuffle"
                seeds[label] = secrets.randbits(128)
                shuffled, _ = matched_shuffle(packet, CUTS, derive(seeds[label], "shuffle"))
                path = WORK / "inputs" / f"{label}.packet.json"
                write(path, shuffled)
                commitments[label] = pin(path)
    path = WORK / "evaluator" / "sealed-seeds.json"
    write(path, seeds)
    path.chmod(0)
    assert not os.access(path, os.R_OK)
    checkpoint("SEALED", status="SEALED_WITHOUT_READS", freeze_commit=freeze_commit,
               seed_commitment=pin_locked_seeds(seeds, path), packet_commitments=commitments,
               solver_runs=0, revealed_answers=0)
    push("Seal a two-language W4 practice panel", [OUT / "SEAL_START.json", OUT / "SEALED.json"])


def pin_locked_seeds(seeds, path):
    import json

    payload = (json.dumps(seeds, indent=2, sort_keys=True) + "\n").encode()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(payload), sha256=sha256(payload).hexdigest())


if __name__ == "__main__":
    setup()
    action, = sys.argv[1:]
    {"stage0": stage0, "stage1": stage1, "freeze": freeze, "stage3": stage3,
     "proposal-check": proposal_check, "extend": extend_development}[action]()
