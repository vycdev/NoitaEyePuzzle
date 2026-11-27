"""Check all-row menu recall on the opened W4 practice decks."""

from collections import Counter
from math import prod
import os
from pathlib import Path
from resource import RUSAGE_CHILDREN, getrusage
from shutil import copy2
from time import process_time
import sys
from unittest.mock import patch

import cp1876_pilot as ties
import cr1413_prepare
import ctw1873_practice as geometry
import ex1890_exposure as exposure
import fl1887_intake as ladder
import jm1896_run as archived
import jm1896_solver as solver
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from lw1780_layout import physical
from rc1879_moves import equivalent_row
from se1731_panel import checked
from wr1784_rule import bans

WORK = ROOT / "generated/wide360_1909"
OUT = ROOT / "results/wide360_1909_20261127"
REPRODUCE = os.environ.get("WD1909_REPRODUCE") == "1"
if REPRODUCE:
    WORK = WORK / "wd1909_reproduction"
    OUT = WORK / "receipts"
ARCHIVE = ROOT / "results/jointmenu_1896_20261127"
LANE2 = ROOT.parent / "NoitaEyePuzzle-lane2"
SCRIPT = Path(__file__).resolve()
TAGS = ("FA-360", "FB-360", "EN1-600")
AWAKE = 12600
CPU = 8000
RESERVE = 120


def receipt(label):
    return OUT / f"wd1909_{label}.json"


def elapsed():
    return awake() - read(receipt("START"))["start_awake"]


def remaining():
    return AWAKE - elapsed()


def used_cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def checkpoint(label, status, **details):
    fields = dict(utc=utc(), awake_seconds=round(elapsed(), 3),
                  process_cpu_seconds=round(used_cpu(), 6), status=status, **details)
    write(receipt(label), fields)
    print(label, status, fields["awake_seconds"], fields["process_cpu_seconds"], flush=True)
    return fields


def begin(label, **details):
    if remaining() <= RESERVE or used_cpu() >= CPU - RESERVE:
        raise TimeoutError(f"Reached the closeout reserve before {label}")
    return checkpoint(f"{label}_START", "RUNNING", free_bytes=free_disk(), **details)


def copy_verified(spec, directory):
    relative = Path(spec["path"])
    assert relative.parts[:2] in {("generated", "jointmenu_1896"),
                                  ("generated", "copypilot_1876")}
    assert ".." not in relative.parts
    directory.mkdir(parents=True, exist_ok=True)
    source = LANE2 / relative
    target = directory / relative.name
    verify(spec, source)
    copy2(source, target)
    return verify(spec, target)


def load(spec):
    return read(checked(spec))


def prepare_archive():
    intake = read(ARCHIVE / "jm1896_INTAKE.json")
    protocol = read(ARCHIVE / "jm1896_FREEZE.json")
    code = [verify(spec) for spec in protocol["code"]]
    assets = {name: copy_verified(spec, WORK / "assets")
              for name, spec in intake["native_assets"].items()}
    detector = copy_verified(intake["detector"], WORK / "assets")
    decks = {}
    for tag in TAGS:
        deck, quota = tag.split("-")
        wire = intake["decks"][deck]
        arm = wire["frozen"][quota]
        prior = read(ARCHIVE / f"jm1896_{tag}_MENUS.json")
        directory = WORK / "inputs"
        packet = copy_verified(arm["packet"], directory)
        mask = copy_verified(arm["mask"], directory)
        truth = copy_verified(wire["truth"], WORK / "evaluator")
        windows = copy_verified(wire["windows"], directory)
        menus = {name: copy_verified(spec["input"], directory)
                 for name, spec in prior["domains"]["arms"].items()}
        starts = [copy_verified(spec, WORK / "starts") for spec in prior["proposals"]]
        assert len(starts) == 19
        index = [int(Path(spec["path"]).stem.rsplit("start", 1)[1]) for spec in starts]
        assert tuple(index) == archived.prior.runner.STARTS
        proposals = []
        for i, spec in zip(index, starts, strict=True):
            data = load(spec)
            proposals.append(dict(index=i, proposal=spec, hits=data["prefix_hits"],
                                  loss=data["stats"]["best_surrogate_loss"]))
        selected = archived.prior.runner.choose(proposals)
        assert selected["index"] == prior["selected_index"]
        data, codes = load(packet), load(mask)["mask"]
        assert exposure.digest(data["ciphertext"]) == wire["ciphertext_sha256"]
        assert [sum(value == code for row in codes for value in row) for code in (1, 2)] == [
            arm["supplied"], arm["copied"]]
        assert all((x is not None) == bool(code) for row, mask_row in zip(data["crib"], codes, strict=True)
                   for x, code in zip(row, mask_row, strict=True))
        assert sum(ties.cuts(data["crib"])) == arm["contiguous"]
        roundtrip = physical(data, load(truth), frozen_law=False)
        assert roundtrip == dict(forward=True, reverse=True, decoded=True, messages=9, letters=1027)
        rebuilt = archived.domains(tag, data, codes, dict(rows=proposals, selection=selected))
        for name, spec in menus.items():
            verify(spec, ROOT / rebuilt["arms"][name]["input"]["path"])
        assert rebuilt["weakness"] == prior["domains"]["weakness"]
        decks[tag] = dict(packet=packet, mask=mask, truth=truth, windows=windows, menus=menus,
                          ciphertext_sha256=wire["ciphertext_sha256"], starts=starts,
                          selected_index=selected["index"], roundtrip=roundtrip,
                          supplied=arm["supplied"], effective=arm["effective"], contiguous=arm["contiguous"],
                          weak_rule=rebuilt["weakness"], domains=rebuilt["arms"],
                          source_receipt=pin(ARCHIVE / f"jm1896_{tag}_MENUS.json"))
    return decks, assets, detector, code


def shuffle_control(fa, detector):
    packet, windows = load(fa["packet"]), load(fa["windows"])
    seed = ladder.seed("FA", "shuffle")
    with patch.object(geometry, "DETECTOR", checked(detector)), patch.object(
            cr1413_prepare, "matched_null", ladder.shuffle_with_fixed_messages):
        control, audit = ties.shuffle(packet, windows, seed)
    assert all(control[field] == packet[field] for field in packet if field != "ciphertext")
    assert all(Counter(left) == Counter(right) for left, right in
               zip(control["ciphertext"], packet["ciphertext"], strict=True))
    assert all(left != right for row in control["ciphertext"] for left, right in zip(row, row[1:]))
    assert all(before == after for row, left, right in zip(packet["crib"], packet["ciphertext"],
               control["ciphertext"], strict=True)
               for x, before, after in zip(row, left, right, strict=True) if x is not None)
    output = archived.local("shuffle-360", "packet")
    write(output, control)
    null_packet = pin(output)
    fa_inputs = archived.prepare("FA-360-pair", fa)
    null_inputs = archived.prepare("shuffle-360", {"packet": null_packet})
    if ties.has_equal_menus(fa_inputs, null_inputs):
        menus, starts = fa["menus"], fa["starts"]
        source, proposal_cpu = "verified identical FA-360 prefix, evidence and root", 0
    else:
        proposed = archived.propose("shuffle-360", null_inputs)
        domains = archived.domains("shuffle-360", control, load(fa["mask"])["mask"], proposed)
        menus = {arm: row["input"] for arm, row in domains["arms"].items()}
        starts = [row["proposal"] for row in proposed["rows"]]
        source, proposal_cpu = "unchanged 1896 nineteen-start proposer", proposed["cpu_seconds"]
    return dict(packet=null_packet, mask=fa["mask"], audit=audit, starting_seed=seed,
                source=source, proposal_cpu_seconds=proposal_cpu, menus=menus, starts=starts,
                fa_proposer=fa_inputs, shuffle_proposer=null_inputs,
                ciphertext_sha256=exposure.digest(control["ciphertext"]),
                supplied=fa["supplied"], effective=fa["effective"], contiguous=fa["contiguous"])


def stage0():
    begin("STAGE0", prior=pin(ARCHIVE / "jm1896_FREEZE.json"),
          reviewed=["notes/IDEAS.md", "data/research-map.json", "notes/JOINTMENU_20261127.md"],
          distinction="1896 tested arm A below 480. This step audits the arm B unions.")
    archived.configure()
    decks, assets, detector, code = prepare_archive()
    checkpoint("INTAKE", "VERIFIED", decks=decks, assets=assets, detector=detector, archived_code=code)
    fa = decks["FA-360"]
    raw, timing = archived.invoke_solver(fa["packet"], fa["menus"]["A"], "FA-360-replay", "A")
    original = read(ARCHIVE / "jm1896_FA-360_A.json")["search"]
    for field in ("status", "reason", "sat_calls", "filtered_sizes", "propagation"):
        assert raw[field] == original[field], (field, raw[field], original[field])
    assert [(r["rank_width"], r["status"]) for r in raw["partial"]] == [
        (r["rank_width"], r["status"]) for r in original["partial"]]
    checkpoint("ARM_A_REPLAY", "PROVED_KEYLESS", search=raw, timing=timing)
    control = shuffle_control(fa, detector)
    checkpoint("STAGE0", "PASS", decks=decks, shuffle=control,
               archived_fa_proof=pin(ARCHIVE / "jm1896_FA-360_A.json"),
               replay=pin(receipt("ARM_A_REPLAY")), intake=pin(receipt("INTAKE")))


def neighbours(text, mask, cipher, alphabet):
    rows = [dict(supplied_uses=0, copied_uses=0, hidden_uses=0, terminal_uses=0,
                 original_unequal_adjacent_uses=0, effective_unequal_adjacent_uses=0,
                 supplied_left=set(), supplied_right=set(), effective_left=set(), effective_right=set(),
                 planted_left=set(), planted_right=set()) for _ in range(alphabet)]
    for letters, codes, glyphs in zip(text, mask, cipher, strict=True):
        for t, (x, code) in enumerate(zip(letters, codes, strict=True)):
            row = rows[x]
            if t + 1 == len(letters):
                row["terminal_uses"] += 1
            else:
                row[("hidden_uses", "supplied_uses", "copied_uses")[code]] += 1
                y, after = letters[t + 1], codes[t + 1]
                rows[x]["planted_right"].add(y)
                rows[y]["planted_left"].add(x)
                if code and after:
                    rows[x]["effective_right"].add(y)
                    rows[y]["effective_left"].add(x)
                    row["effective_unequal_adjacent_uses"] += glyphs[t] != glyphs[t + 1]
                if code == after == 1:
                    rows[x]["supplied_right"].add(y)
                    rows[y]["supplied_left"].add(x)
                    row["original_unequal_adjacent_uses"] += glyphs[t] != glyphs[t + 1]
    return [{k: sorted(v) if isinstance(v, set) else v for k, v in row.items()} for row in rows]


def recall(packet, truth, mask, domains):
    known = bans(packet["crib"], packet["ciphertext"], packet["a"])
    exposures = neighbours(truth["plaintext"], mask, packet["ciphertext"], packet["a"])
    grades = []
    for x, (options, planted, row) in enumerate(zip(domains, truth["T"], exposures, strict=True)):
        for rank, option in enumerate(options, 1):
            if option == planted or equivalent_row(packet, truth, x, option, known[x]):
                grade = dict(found=True, first_equivalent_rank=rank, exact_present=planted in options)
                break
        else:
            grade = dict(found=False, first_equivalent_rank=None, exact_present=False)
        grades.append(dict(letter=x, menu_size=len(options), **grade, **row))
    return grades


def known_text_audit(packet, truth, domains):
    """Try to certify exact text with unrestricted reset and coordinated menu choices."""
    opened = packet | {"crib": truth["plaintext"]}
    choices = solver.filtered(opened, domains)
    basic = dict(legal_sizes=list(map(len, choices)))
    if any(not row for row in choices):
        return basic | dict(status="PROVED_NO_EXACT_TEXT", reason="empty legal row")
    feasible, _, history = solver.propagate_prefix(opened, choices)
    if feasible is None:
        return basic | dict(status="PROVED_NO_EXACT_TEXT", reason="incompatible full-text glyph routes",
                            propagation=history)
    return basic | dict(status="UNRESOLVED", propagation=history,
                        remaining_sizes=list(map(len, feasible)), remaining_product=prod(map(len, feasible)))


def stage1():
    begin("STAGE1", scope="Opened evaluator. No planted text or move information enters the reader.")
    decks = read(receipt("STAGE0"))["decks"]
    audits = {}
    for tag, deck in decks.items():
        packet, truth, mask, domains = map(load, (deck["packet"], deck["truth"], deck["mask"], deck["menus"]["B"]))
        grades = recall(packet, truth, mask["mask"], domains)
        assert [row["original_unequal_adjacent_uses"] for row in grades] == deck["weak_rule"]["adjacent_uses"]
        missing = [row["letter"] for row in grades if not row["found"]]
        exact = archived.evaluator_membership(packet, truth, {"arms": {"B": {"input": deck["menus"]["B"]}}})["B"]
        if exact["status"] != "EXACT_TEXT_WITNESS":
            exact.update(known_text_audit(packet, truth, domains))
        row = checkpoint(f"RECALL_{tag}", exact["status"], missing_rows=missing, missing_count=len(missing),
                         rows=grades, exact_text=exact)
        audits[tag] = dict(missing_rows=missing, missing_count=len(missing),
                           exact_text_status=row["status"], receipt=pin(receipt(f"RECALL_{tag}")))
    admitted = [tag for tag in TAGS if tag.endswith("-360") and
                audits[tag]["exact_text_status"] == "EXACT_TEXT_WITNESS"]
    checkpoint("STAGE1", "ADMIT" if admitted else "HOLD", audits=audits, admitted=admitted)


def forward_equivalence(packet, truth, domains):
    """Independently replay every single-row replacement using literal card arrays."""
    import numpy as np

    n = packet["n"]
    reset = np.asarray(truth["q"], dtype=np.int16)
    sites = packet["sites"]
    transitions = (np.asarray(truth["T"], dtype=np.int16) + 1) % n
    fixed = dict(packet["moves"])
    for x, options in enumerate(domains):
        live = np.asarray([i for i, row in enumerate(options)
                           if sorted(row) == list(range(n))
                           and sum(j != source for j, source in enumerate(row)) <= (4 if x else 0)
                           and (x not in fixed or row == fixed[x])], dtype=np.intp)
        alternate = (np.asarray(options, dtype=np.int16) + 1) % n
        for letters, glyphs in zip(truth["plaintext"], packet["ciphertext"], strict=True):
            frame = np.tile(reset, (len(live), 1))
            for letter, glyph in zip(letters, glyphs, strict=True):
                matches = frame[:, sites[letter]] == glyph
                if not matches.all():
                    live, frame = live[matches], frame[matches]
                if not live.size:
                    break
                if letter == x:
                    frame = np.take_along_axis(frame, alternate[live], axis=1)
                else:
                    frame = frame[:, transitions[letter]]
            if not live.size:
                break
        yield (live + 1).tolist()


def recall_table(reports):
    labels = "abcdefghijklmnopqrstuvwxyz␠"

    def letters(indices):
        return "".join(labels[i] for i in indices) or "—"

    lines = ["# Missing replay-equivalent rows",
             "", "Uses count occurrences where a move can affect a later read. "
             "Supplied and copied uses are counted separately. The left and right columns "
             "list distinct letters in originally supplied adjacent pairs. "
             "The receipt for each deck also gives copy-expanded and full planted neighbours.",
             "", "| Deck | Row | Letter | Supplied uses | Copied uses | Left | Right |",
             "| --- | ---: | --- | ---: | ---: | --- | --- |"]
    for tag, report in reports.items():
        for row in report["rows"]:
            if not row["found"]:
                x = row["letter"]
                lines.append(f"| {tag} | {x} | {labels[x]} | {row['supplied_uses']} | "
                             f"{row['copied_uses']} | {letters(row['supplied_left'])} | "
                             f"{letters(row['supplied_right'])} |")
    return "\n".join(lines) + "\n"


def audit_and_close():
    begin("STAGE1_VALIDATION")
    stage1 = read(receipt("STAGE1"))
    assert stage1["status"] == "HOLD" and not stage1["admitted"]
    stage0 = read(receipt("STAGE0"))
    reports, validation = {}, {}
    for tag in TAGS:
        deck = stage0["decks"][tag]
        packet, truth, domains = map(load, (deck["packet"], deck["truth"], deck["menus"]["B"]))
        report = reports[tag] = load(stage1["audits"][tag]["receipt"])
        ranks = list(forward_equivalence(packet, truth, domains))
        for row, equivalent in zip(report["rows"], ranks, strict=True):
            assert row["found"] == bool(equivalent)
            assert row["first_equivalent_rank"] == (equivalent[0] if equivalent else None)
        validation[tag] = dict(rows=len(ranks), options=sum(map(len, domains)),
                               equivalent_counts=list(map(len, ranks)))
    table = OUT / "wd1909_RECALL_TARGETS.md"
    table.write_text(recall_table(reports))
    checkpoint("STAGE1_VALIDATION", "PASS", replay="Independent literal arrays, complete messages",
               case_checks=validation, recall_targets=pin(table))
    for stage in ("STAGE2", "STAGE3"):
        begin(stage, recall_gate=pin(receipt("STAGE1")))
        checkpoint(stage, "GATED_BY_RECALL", reader_calls=0, solver_cpu_seconds=0)

    begin("STAGE4")
    baseline = stage1["process_cpu_seconds"]
    replay_cpu = read(receipt("ARM_A_REPLAY"))["timing"]["cpu_seconds"]
    tracked = dict(date="2026-11-27", step=1909, allocation="1887 frozen and 1876 tied EN1",
                   solver="W4 supplied-site 19-start menu union, jm1896 / CaDiCaL 1.9.5",
                   result_360="0 new reads across 2 decks; 0 A8/B reader calls",
                   result_600="EN1 recall only; 0 A8/B reader calls",
                   budget=f"{archived.ARM_CPU:,} CPU seconds per proposed reader arm; gated by recall",
                   solver_cpu_seconds=replay_cpu, counted_progress=False)
    checkpoint("TRACKED_ROW", "NO_NEW_READ", **tracked)
    checkpoint(
        "STAGE4", "RECALL_WALL", new_reads=0, finnish_decks=2,
        exact_text_witnesses=0, long_job_requested=False,
        long_job_reason="Every deck missed planted-equivalent rows. No reader was admitted or capped.",
        cpu_through_closeout=round(baseline + used_cpu(), 6), historical_solver_replay_cpu=replay_cpu,
        new_reader_cpu=0, owner_gate_credit=0, eye_access=False, bulk_deleted_bytes=0,
        retained_bulk_bytes=sum(path.stat().st_size for path in WORK.rglob("*") if path.is_file()),
        retained="Verified menus, starts, practice decks, shuffle, native assets and replay receipts",
        tracked=pin(receipt("TRACKED_ROW")), source=pin(SCRIPT), recall_targets=pin(table))


def main():
    action = sys.argv[1]
    if action == "worker":
        ties.WORK = WORK
        ties.worker(*sys.argv[2:])
        return
    environment(WORK / "tmp")
    for folder in ("inputs", "solve", "logs"):
        (WORK / folder).mkdir(exist_ok=True)
    archived.WORK, archived.OUT, archived.SCRIPT = WORK, OUT, SCRIPT
    archived.remaining, archived.RESERVE = remaining, RESERVE
    if action == "intake":
        if REPRODUCE:
            OUT.mkdir(exist_ok=True)
            write(receipt("START"), dict(utc=utc(), start_awake=awake(), hard_awake_seconds=AWAKE,
                                         clock="CLOCK_UPTIME_RAW", total_cpu_seconds=CPU,
                                         workers_max=2, initial_free_bytes=free_disk()))
        stage0()
        stage1()
    elif action == "recall":
        stage1()
    elif action == "close":
        audit_and_close()
    else:
        raise ValueError(action)


if __name__ == "__main__":
    main()
