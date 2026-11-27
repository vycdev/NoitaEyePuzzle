"""Check the archived legal alternatives, then run the pinned W4 reader if admitted."""

from collections import defaultdict
from hashlib import sha256
from math import prod
from pathlib import Path
from sys import argv
from time import process_time
from unittest.mock import patch

import am1894_run as run
from am1894_count import Counter, MENU_LIMIT, ROW_SECONDS, SOURCE, build, local_count, toy_checks
import cr1413_prepare
import wr1784_repair
from ft1578_runtime import ROOT, environment, pin, read, verify, write
from lw1780_layout import physical
from rc1879_moves import equivalent_row, row_grades
from se1731_panel import checked, confirm_pushed
from sp1710_run import make_first
from wr1784_rule import bans, row_legal

ORDER = ("FA-480", "FB-480", "FA-360", "FB-360", "EN1-600", "FA-360-shuffle")
JOINT_LIMIT = wr1784_repair.MAX_COMBINATIONS
SCOPE = "Opened synthetic W4 practice puzzles with supplied floor sites. Zero owner-gate credit."
VERDICT = ("A legal key must re-encrypt all nine messages exactly, recover at least 1007 of "
           "1027 planted letters, and certify every difference by the step 1887 Check A replay. "
           "An alternative key with the same text counts. A capped shuffle remains unresolved.")


def native_counter():
    source, library = build(run.WORK / "assets")
    return Counter(library), [pin(source), pin(library)]


def evidence(tag, packet, mask, menu, native, *, truth=None, selected_diagnosis=False,
             cpu_allowance=None):
    """Produce alternatives from public puzzle inputs before replay grading."""
    start = process_time()
    weak = run.weak_rows(packet, mask)
    flagged = weak["flagged"]
    selected = menu["selection"]["index"]
    by_start = {}
    global_novel = defaultdict(set)
    added_files = {}
    flags = {}
    target_rows = {}
    for item in menu["rows"]:
        index = item["index"]
        raw = read(checked(item["proposal"]))
        counts = {}
        extras = [[] for _ in range(packet["a"])]
        targets = set(flagged)
        if selected_diagnosis and index == selected:
            # This controls the report only. The widened proposal uses the frozen flags.
            targets.update(row_grades(packet, truth, raw["T"])["wrong_letters"])
        for x in sorted(targets):
            if cpu_allowance is not None and process_time() - start >= cpu_allowance - ROW_SECONDS:
                raise TimeoutError("The full widening work did not fit the proposal allowance")
            if run.remaining() <= run.RESERVE + ROW_SECONDS:
                raise TimeoutError("The widening work reached the awake closeout reserve")
            values, full = native.list(packet, raw["T"], x)
            existing = {tuple(row) for row in raw["rankings"][x]}
            novel = [row for row in values if tuple(row) not in existing]
            if x in flagged:
                extras[x] = novel
                global_novel[x].update(map(tuple, novel))
            counts[x] = full | dict(novel_if_flagged=len(novel), flagged=x in flagged)
            if selected_diagnosis and index == selected:
                _, prefix = native.list(packet, raw["T"], x, hidden=False)
                counts[x] |= dict(prefix_only=prefix, row_only_count=local_count(packet, x))
            if full["status"] != "EXACT" and x in flagged:
                flags[f"{index}/{x}"] = full["status"]
        if any(extras):
            extra_path = run.WORK / "solve" / f"{tag}.start{index:02}.alternatives.json"
            write(extra_path, dict(rankings=extras))
            added_files[str(index)] = pin(extra_path)
        by_start[index] = counts
        target_rows[index] = dict(proposal=item["proposal"], extras=added_files.get(str(index)))
    result = dict(weak=weak, selected_start=selected, selected=by_start[selected], per_start=by_start,
                  effective_exact_novel_counts={x: len(global_novel[x]) for x in flagged},
                  novel_joint_product=prod(1 + len(global_novel[x]) for x in flagged),
                  flagged_capped=flags, files=added_files,
                  started=menu["completed"], proposal_cpu=menu["cpu_seconds"],
                  widening_cpu=round(process_time() - start, 6))
    if truth is not None:
        result["grade"] = grade_menus(packet, truth, selected, target_rows, native)
    return result


def grade_menus(packet, truth, selected, target_rows, native):
    baseline = read(checked(target_rows[selected]["proposal"]))
    grade = row_grades(packet, truth, baseline["T"])
    known = bans(packet["crib"], packet["ciphertext"], packet["a"])
    wrong = grade["wrong_letters"]
    by_row = {x: dict(locally_legal=row_legal(truth["T"][x], x, packet["sites"], packet["n"], known[x]),
                      exact_in_original_starts=0, equivalent_in_original_starts=0,
                      exact_in_added_starts=0, equivalent_in_added_starts=0)
              for x in wrong}
    for index, paths in target_rows.items():
        raw = read(checked(paths["proposal"]))
        extra = read(checked(paths["extras"]))["rankings"] if paths["extras"] else [[] for _ in known]
        for x, item in by_row.items():
            planted = truth["T"][x]
            for label, options in (("original", raw["rankings"][x]), ("added", extra[x])):
                exact = planted in options
                equivalent = exact or any(equivalent_row(packet, truth, x, row, known[x]) for row in options)
                item[f"exact_in_{label}_starts"] += exact
                item[f"equivalent_in_{label}_starts"] += equivalent
            values, membership = native.list(packet, raw["T"], x, only=planted)
            item.setdefault("conditional_full_starts", []).append(
                dict(index=index, admits=bool(values), status=membership["status"]))
            if index == selected:
                values, prefix = native.list(packet, raw["T"], x, only=planted, hidden=False)
                item["conditional_prefix_selected"] = bool(values)
                item["conditional_prefix_selected_status"] = prefix["status"]
                item["conditional_full_selected"] = item["conditional_full_starts"][-1]["admits"]
    return grade | dict(rows=by_row)


def diagnosis():
    run.begin("DIAGNOSIS")
    inputs = read(run.receipt("INPUTS"))
    archived = read(run.receipt("ARCHIVE_PROPOSALS"))
    native, assets = native_counter()
    toy = toy_checks(native)
    truth = run.expose.load(inputs["decks"]["FA"]["truth"])
    results = {}
    arms = {run.RUN_A: inputs["decks"]["FA"]["frozen"]["480"], run.RUN_B: inputs["oracle"]}
    expected = {run.RUN_A: [3, 6, 9, 17], run.RUN_B: [3, 6, 9, 17, 24]}
    for tag, arm in arms.items():
        packet = run.expose.load(arm["packet"])
        assert physical(packet, truth, frozen_law=False)["letters"] == 1027
        allowance = None if tag == run.RUN_B else run.PROPOSAL - archived["menus"][tag]["cpu_seconds"]
        result = evidence(tag, packet, run.check_mask(arm), archived["menus"][tag], native,
                          truth=truth, selected_diagnosis=True, cpu_allowance=allowance)
        assert result["grade"]["wrong_letters"] == expected[tag], (tag, result["grade"])
        results[tag] = result
        print(tag, {x: (r["status"], r["count"], r["prefix_only"]["count"])
                    for x, r in result["selected"].items()}, flush=True)
    oracle_archive = read(run.expose.receipt("PILOT"))["grades"]["FA-480-oracle"]["diagnosis"]
    assert {str(x): row["exact_in_original_starts"]
            for x, row in results[run.RUN_B]["grade"]["rows"].items()} == oracle_archive[
                "starts_with_exact_planted_wrong_row"]
    gate_arm = results[run.RUN_A]
    missed = sorted(set(expected[run.RUN_A]) - set(gate_arm["weak"]["flagged"]))
    too_big = gate_arm["novel_joint_product"] > JOINT_LIMIT
    run.checkpoint("STAGE0", status="DIAGNOSED", scope=SCOPE, counts=results, native=assets, toys=toy,
                   archived=pin(run.receipt("ARCHIVE_PROPOSALS")), inputs=pin(run.receipt("INPUTS")),
                   gate=dict(missed_wrong_rows=missed, too_big=too_big, joint_limit=JOINT_LIMIT,
                             pilot_admitted=not missed and not too_big))


def merged_rankings(original, novel):
    """Give newly certified alternatives priority without editing the original list."""
    return [list(map(list, dict.fromkeys(map(tuple, [*added, *old]))))
            for old, added in zip(original, novel, strict=True)]


def singleton_check():
    first = {"rankings": [[[0, 1, 2]], [[1, 0, 2]]]}
    same = merged_rankings(first["rankings"], first["rankings"])
    assert same == first["rankings"]
    assert wr1784_repair.menus([], first) == wr1784_repair.menus([], {"rankings": same})
    return dict(status="PASS", rows=2, reader_menu_identical=True)


def shuffle_input(inputs):
    fa = inputs["decks"]["FA"]
    arm = fa["frozen"]["360"]
    packet, windows = (run.expose.load(spec) for spec in (arm["packet"], fa["windows"]))
    seed = int.from_bytes(sha256(b"Noita/1894/FA-360/shuffle").digest()[:16], "big")
    detector = checked(read(run.receipt("INTAKE"))["detector"])
    with patch.object(run.ladder.geometry, "DETECTOR", detector), patch.object(
            cr1413_prepare, "matched_null", run.ladder.shuffle_with_fixed_messages):
        shifted, audit = run.ties.shuffle(packet, windows, seed)
    assert shifted["crib"] == packet["crib"] and shifted["sites"] == packet["sites"]
    assert all(g == new for body, alt, crib in zip(packet["ciphertext"], shifted["ciphertext"],
                                                   packet["crib"], strict=True)
               for g, new, x in zip(body, alt, crib, strict=True) if x is not None)
    path = run.local("FA-360-shuffle", "packet")
    write(path, shifted)
    return arm | dict(tag="FA-360-shuffle", packet=pin(path), audit=audit, starting_seed=seed,
                      ciphertext_sha256=run.expose.digest(shifted["ciphertext"]))


def freeze():
    run.begin("STAGE1")
    diagnostic = read(run.receipt("STAGE0"))
    singleton = singleton_check()
    if not diagnostic["gate"]["pilot_admitted"]:
        run.checkpoint("STAGE1", status="POWER_GATE_STOP", gate=diagnostic["gate"], singleton=singleton)
        return
    inputs = read(run.receipt("INPUTS"))
    shuffle = shuffle_input(inputs)
    ladder_freeze = read(run.expose.OLD / "fl1887_FREEZE.json")
    recipe = read(run.ties.receipt("PROTOCOL"))
    assert ladder_freeze["starts"] == recipe["starts"] == list(run.runner.STARTS)
    local_code = [pin(path) for path in (run.SCRIPT, Path(__file__).resolve(),
                                        ROOT / "scripts/am1894_count.py", SOURCE,
                                        ROOT / "scripts/ls1812_rows.py", ROOT / "scripts/rg1797_rows.py")]
    pins = ladder_freeze["code"] + local_code
    for spec in pins:
        verify(spec)
    run.checkpoint("STAGE1", status="FROZEN", singleton=singleton, shuffle=shuffle, gate=diagnostic["gate"])
    run.checkpoint(
        "FREEZE", status="FROZEN_BEFORE_ANY_READER_CALL", scope=SCOPE, verdict=VERDICT,
        stage0=pin(run.receipt("STAGE0")), stage1=pin(run.receipt("STAGE1")),
        inputs=pin(run.receipt("INPUTS")), deck_digests={tag: deck["ciphertext_sha256"]
                                                      for tag, deck in inputs["decks"].items()},
        masks={f"{tag}-{quota}": arm["mask"]
               for tag, deck in inputs["decks"].items() for quota, arm in deck["frozen"].items()},
        reader=ladder_freeze["reader_commit"], reader_freeze=ladder_freeze["reader_freeze"],
        pipeline="Unchanged 1791 W4 proposal schedule and 1876 copy-tie wiring; sparse suffix enumeration adds rankings",
        code=pins, assets=read(run.receipt("INTAKE"))["native_assets"], starts=run.runner.STARTS,
        weakness=run.WEAK_RULE, threshold=run.WEAK_LIMIT, row_count_limit=MENU_LIMIT,
        row_awake_cap=ROW_SECONDS, joint_product_limit=JOINT_LIMIT,
        priority="At the winning start, put novel legal rows before original rankings for weak rows "
                 "while retaining the original scores, selected guess and margins. The original "
                 "19 ranking files and their novel alternatives feed the unchanged reader.",
        budgeting=dict(proposal_cpu=run.PROPOSAL, reader_cpu=run.READER, root_cpu=100, workers=2,
                       total_cpu=run.CPU_LIMIT, awake=run.AWAKE_LIMIT, awake_reserve=run.RESERVE),
        admission="Full budgets only. Skip later decks after a failed pilot. "
                  "Run the shuffle only when its full allowance fits. A matched menu may be reused "
                  "only if its complete ciphertext legality input matches.",
        order=ORDER)
    paths = [run.receipt("FREEZE"), run.SCRIPT, Path(__file__).resolve(), ROOT / "scripts/am1894_count.py",
             run.WORK / ".gitignore", *(p for p in sorted(run.OUT.glob("am1894_*.json"))
                                       if p != run.receipt("FREEZE"))]
    revision = run.runtime.push("Freeze step 1894 W4 legal-alternative menus", paths)
    assert confirm_pushed(run.receipt("FREEZE")) == revision
    run.checkpoint("FREEZE_PUSHED", status="ON_ORIGIN_MAIN", revision=revision)


def reader_job(tag, entry, menu, widened):
    packet = checked(entry["packet"])
    root = checked(entry["domains"])
    selected = menu["selection"]
    first = run.WORK / "solve" / f"{tag}.first.json"
    source = run.WORK / "solve" / f"{tag}.reader-input.json"
    make_first(read(checked(selected["proposal"])), checked(selected["soft"]), first)
    extra = widened["files"].get(str(selected["index"]))
    if extra:
        original = read(first)
        new = read(checked(extra))["rankings"]
        original["rankings"] = merged_rankings(original["rankings"], new)
        write(first, original)
    paths = [checked(row["proposal"]) for row in menu["rows"]]
    paths += [checked(spec) for spec in widened["files"].values()]
    write(source, dict(menus=list(map(str, paths)), reader_cpu=run.READER, concluded=[]))
    return run.runner.exact_job(tag, "reader", packet, root, first, source, run.READER)


def previous_cpu():
    stages = ("INPUTS", "ARCHIVE_PROPOSALS", "STAGE0", "FREEZE_PUSHED")
    return sum(row["process_and_children_cpu_seconds"]
               for label in stages if (row := read(run.receipt(label))))


def trial(label, entry, menu, widened, truth):
    assert menu["completed"] == 19
    assert menu["cpu_seconds"] + widened["widening_cpu"] <= run.PROPOSAL
    tag = f"am1894_{label}"
    job, output = reader_job(tag, entry, menu, widened)
    timing = run.runtime.wait(job)
    packet = checked(entry["packet"])
    result = run.runner.result(job, output, timing, packet)
    witness = run.expose.load(result["witness"]) if result["witness"] else None
    certificate = compact = returned_rows = None
    if witness is not None and truth is not None:
        with patch.object(run.ladder, "remaining", run.remaining):
            certificate = run.ladder.certify(read(packet), truth, witness)
        from ex1890_run import compress
        compact = compress(truth, witness, certificate)
        assert run.expose.reconstruct(truth, compact) == witness
        returned_rows = row_grades(read(packet), truth, witness["T"])
    elif witness:
        physical(read(packet), witness, frozen_law=False)
    for field in ("events", "forced_rows"):
        result.pop(field)
    return run.checkpoint(label, status=result["status"], decision=result,
                          read=bool(certificate and certificate["read"]), certificate=certificate,
                          compact_replay=compact, returned_rows=returned_rows,
                          proposed_rows=widened.get("grade"), proposal_cpu=menu["cpu_seconds"],
                          widening_cpu=widened["widening_cpu"])


def full_admission(label, proposal, reader=run.READER):
    cpu_left = run.CPU_LIMIT - previous_cpu() - run.cpu()
    needed = proposal + reader + (100 if proposal else 0)
    admits = cpu_left >= needed + 60 and run.remaining() >= 2 * needed + run.RESERVE
    run.checkpoint(f"ADMIT_{label}", status="PASS" if admits else "BUDGET_GATED",
                   cpu_left=round(cpu_left, 4), requested_cpu=needed)
    return admits


def run_trials():
    frozen = read(run.receipt("FREEZE"))
    assert confirm_pushed(run.receipt("FREEZE")) == read(run.receipt("FREEZE_PUSHED"))["revision"]
    for spec in (*frozen["code"], *frozen["assets"].values(), frozen["reader_freeze"],
                 frozen["stage0"], frozen["stage1"], frozen["inputs"]):
        verify(spec)
    run.configure()
    run.begin("STAGE2")
    inputs = read(run.receipt("INPUTS"))
    archive = read(run.receipt("ARCHIVE_PROPOSALS"))
    stage0 = read(run.receipt("STAGE0"))
    diagnosis = stage0["counts"]
    fa = inputs["decks"]["FA"]
    result = None
    if full_admission("FA-480", 0):
        result = trial("FA-480", archive["entries"][run.RUN_A], archive["menus"][run.RUN_A],
                       diagnosis[run.RUN_A], run.expose.load(fa["truth"]))
    passed = bool(result and result["read"])
    run.checkpoint("STAGE2", status="READ" if passed else "MISSED" if result else "BUDGET_GATED",
                   decision=pin(run.receipt("FA-480")) if result else None)
    run.begin("STAGE3")
    outcomes = {}
    widened_cases = {}
    if passed:
        native = Counter(checked(stage0["native"][-1]))
        shuffle = read(run.receipt("STAGE1"))["shuffle"]
        for name in ORDER[1:]:
            run.begin(name)
            if not full_admission(name, run.PROPOSAL):
                outcomes[name] = "BUDGET_GATED"
                continue
            if name.endswith("shuffle"):
                arm, truth = shuffle, None
            else:
                deck_id, quota = name.split("-")
                deck = inputs["decks"][deck_id]
                arm, truth = deck["frozen"][quota], run.expose.load(deck["truth"])
            tag = f"am1894_{name}"
            entry = run.prepare(tag, arm)
            menu = run.paired.proposals({tag: entry}, tag)[tag]
            if menu["status"] != "COMPLETE":
                outcomes[name] = menu["status"]
                continue
            packet = run.expose.load(arm["packet"])
            remaining = run.PROPOSAL - menu["cpu_seconds"]
            try:
                widened = evidence(tag, packet, run.check_mask(arm), menu, native,
                                   truth=truth, cpu_allowance=remaining)
            except TimeoutError as error:
                outcomes[name] = str(error)
                continue
            widened_cases[name] = dict(arm=arm, widened=widened, entry=entry, menu=menu)
            run.checkpoint(f"{name}_MENUS", status="SEALED_LOCALLY", widened=widened)
            result = trial(name, entry, menu, widened, truth)
            outcomes[name] = "READ" if result["read"] else result["status"]
    else:
        outcomes = dict.fromkeys(ORDER[1:], "PILOT_READ_GATE")
    run.checkpoint("STAGE3", status="COMPLETE" if passed else "PILOT_READ_GATE", outcomes=outcomes,
                   lowest_read_retention_inputs={name: row for name, row in widened_cases.items()
                                                 if outcomes[name] == "READ"},
                   charged_cpu_seconds=round(previous_cpu() + run.cpu(), 6))


if __name__ == "__main__":
    environment(run.WORK / "tmp")
    {"diagnose": diagnosis, "freeze": freeze, "run": run_trials}[argv[1]]()
