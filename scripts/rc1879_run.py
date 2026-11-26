"""Check and repair Step 1870's archived L1249 practice shortlists."""

from collections import Counter
from pathlib import Path
from resource import RUSAGE_CHILDREN, getrusage
import sys
from time import process_time

import if1878_floor as archived_check
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from ji1728_run import choose
from ml1870_run import READER_CPU
from rc1879_moves import equivalent_row, fitting_rows, key_grade, row_grades, toys
from se1731_panel import checked, confirm_pushed
from wr1784_repair import fits, masks_for
from wr1784_rule import bans

OUT = ROOT / "results/recall_1879_20261126"
WORK = OUT / "generated"
ARCHIVE = archived_check.ARCHIVE
FLOOR = archived_check.OUT
READER = archived_check.READER
DECKS = archived_check.DECKS
ORDER = ("fi0", "en1", "en0", "shuffle")
ARMS = ("l1249", "w4")


def cpu_seconds():
    children = getrusage(RUSAGE_CHILDREN)
    return round(process_time() + children.ru_utime + children.ru_stime, 6)


def remaining():
    start = read(OUT / "rc1879_start.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def check_clock():
    if remaining() <= 180:
        raise TimeoutError("Reached the awake reserve for closeout")


def checkpoint(tag, **fields):
    left = remaining()
    result = dict(utc=utc(), awake_seconds=round(10800 - left, 3),
                  remaining_awake_seconds=round(left, 3), **fields)
    write(OUT / f"rc1879_{tag}.json", result)
    print(tag, fields.get("status"), result["awake_seconds"], flush=True)
    return result


def begin(stage):
    check_clock()
    checkpoint(f"{stage}_start", status="RUNNING", free_bytes=free_disk())


def label(arm, deck):
    return f"{arm}-pilot-600-{deck}"


def intake():
    source = read(ARCHIVE / "PILOT_INPUTS_600.json")
    prepared = read(ARCHIVE / "PILOT_600_PREPARED.json")["inputs"]
    starts = read(archived_check.ARCHIVE_STARTS)
    packets, keys = archived_check.load_decks()
    return source, prepared, starts, packets, keys


def ledger_check():
    ledger = ROOT / "notes/IDEAS.md"
    research = ROOT / "data/research-map.json"
    nodes = read(research)["nodes"]
    report_matches = [node["id"] for node in nodes if
                      "recall-1879" in node["id"] or any(
                          "results/recall_1879_" in link["path"] for link in node.get("evidence", []))]
    lines = [line for line in ledger.read_text().splitlines()
             if "recall_1879_" in line or "BEGIN_RECALL_1879" in line]
    return dict(ledger=pin(ledger), research_map=pin(research), matching_nodes=report_matches,
                matching_rows=lines, related="1870 narrowed menus and 1878 tested row equivalence")


def stage0():
    begin("stage0")
    ledger = ledger_check()
    if ledger["matching_nodes"] or ledger["matching_rows"]:
        return checkpoint("stage0", status="ALREADY_RAN", ledger=ledger, cpu_seconds=cpu_seconds())
    prior = read(FLOOR / "if1878_stage0.json")
    prior_freeze = read(FLOOR / "if1878_freeze.json")
    old_freeze = read(ARCHIVE / "FREEZE.json")
    reader_freeze = ROOT / "results/w4repair_1784_20261125/FREEZE.json"
    assert prior["status"] == "PASS"
    assert prior["reader"] == old_freeze["reader"] == confirm_pushed(reader_freeze) == READER
    historical = [verify(prior[key]) for key in ("archive_freeze", "archive_proposals", "archive_starts")]
    assert prior["archive_freeze"] == prior_freeze["archive_freeze"]
    assert prior["archive_proposals"] == prior_freeze["case_source"]
    historical.extend(verify(prior_freeze[key]) for key in ("code", "input_receipt", "controls", "floor_protocol"))
    dependencies = {item["path"]: item for item in
                    old_freeze["code"] + old_freeze["generators"] + old_freeze["assets"]}
    for name in ("baseline", "framing", "sources"):
        dependencies[old_freeze[name]["path"]] = old_freeze[name]
    for spec in read(ARCHIVE / "STAGE0.json")["generators"]:
        dependencies.setdefault(spec["path"], spec)
    for spec in dependencies.values():
        verify(spec)
    assert len(dependencies) == prior["pinned_dependencies"]
    source, prepared, starts, packets, keys = intake()
    assert set(packets) == set(ORDER) and source["supplied"] == 600
    assert source["freeze_commit"] == confirm_pushed(ARCHIVE / "FREEZE.json")
    assert len(keys) == prior["keys_verified"] and len(packets) == prior["packets_verified"]
    for tag, item in prepared.items():
        assert item["packet"] == source["cases"][tag]["packet"]
        assert [sum(x is not None for x in line) for line in packets[tag]["crib"]] == archived_check.cuts(600)
        verify(item["domains"])
        verify(item["prefix"])
    proposals = archived_check.proposals()
    pilot = read(ARCHIVE / "PILOT_600.json")["cases"]
    start_order = set(map(str, old_freeze["starting_schedule"]))
    verified = 0
    for arm in ARMS:
        for tag in DECKS:
            name = label(arm, tag)
            rows = starts[name]
            assert set(rows) == start_order
            selected = choose(rows.values())
            assert selected["proposal"] == proposals[name]["selected_menu"] == pilot[name]["selected_menu"]
            assert selected["index"] == proposals[name]["selected_start"]
            for item in rows.values():
                verify(item["proposal"])
                verify(item["soft"])
                verified += 1
    assert verified == prior["proposal_hashes_verified"]
    round_trip = key_grade(packets["en0"], keys["en0"], keys["en0"])
    assert round_trip["status"] == "exact key" and round_trip["replay"] == prior["round_trip"]
    shuffle = packets["shuffle"]
    parent = packets["en0"]
    from cz1759_model import prefix_lengths

    assert shuffle["crib"] == parent["crib"] and shuffle["sites"] == parent["sites"]
    assert prefix_lengths(shuffle["ciphertext"]) == prefix_lengths(parent["ciphertext"])
    for before, after, count in zip(parent["ciphertext"], shuffle["ciphertext"],
                                    archived_check.cuts(600), strict=True):
        assert before[:count] == after[:count] and Counter(before) == Counter(after)
    assert prepared["en0"]["domains"]["sha256"] == prepared["shuffle"]["domains"]["sha256"]
    historical.extend(pin(ARCHIVE / name) for name in ("PILOT_600.json", "PILOT_600_PREPARED.json"))
    historical.extend(pin(FLOOR / f"if1878_{name}.json") for name in ("stage0", "freeze", "stage2"))
    checkpoint("stage0", status="PASS", packets_verified=len(packets), keys_verified=len(keys),
               proposal_hashes_verified=verified, soft_hashes_verified=verified,
               pinned_dependencies=len(dependencies), reader=READER, reader_freeze=pin(reader_freeze),
               historical=historical, round_trip=round_trip["replay"],
               matched_shuffle=True, ledger=ledger, cpu_seconds=cpu_seconds())


def pool_grade(packet, truth, menus):
    observed = bans(packet["crib"], packet["ciphertext"], packet["a"])
    raw, equivalent_only, missing = [], [], []
    for x, menu in enumerate(menus):
        if tuple(truth["T"][x]) in menu:
            raw.append(x)
        elif any(equivalent_row(packet, truth, x, row, observed[x]) for row in menu):
            equivalent_only.append(x)
        else:
            missing.append(x)
    return dict(raw=len(raw), equivalent_only=len(equivalent_only), correct=len(raw) + len(equivalent_only),
                total=len(menus), equivalent_only_letters=equivalent_only, missing_letters=missing)


def repair(packet, root, start_rows, name):
    selected = choose(start_rows.values())
    winner = read(checked(selected["proposal"]))
    original = [dict.fromkeys(map(tuple, menu)) for menu in winner["rankings"]]
    schedules = {}
    for entry in sorted(start_rows.values(), key=lambda item: item["index"]):
        proposal = read(checked(entry["proposal"]))
        for union, menu in zip(original, proposal["rankings"], strict=True):
            union.update(dict.fromkeys(map(tuple, menu)))
        schedules.setdefault(tuple(map(tuple, proposal["T"])), []).append(entry["index"])

    winner_only = [menu.copy() for menu in original]
    repaired = [menu.copy() for menu in original]
    additions = [dict() for _ in original]
    per_schedule = []
    for schedule, indices in schedules.items():
        check_clock()
        moves = list(map(list, schedule))
        counts = []
        for x, union in enumerate(repaired):
            fitting = fitting_rows(packet, moves, x, check_clock)
            assert all(fits(row, masks_for(root, x, packet["n"]), packet["n"]) for row in fitting)
            counts.append(len(fitting))
            if selected["index"] in indices:
                winner_only[x].update(dict.fromkeys(fitting))
            for row in fitting:
                if row not in union:
                    additions[x][row] = None
                    union[row] = None
        per_schedule.append(dict(starts=indices, fitting_count_by_letter=counts))
    target = WORK / f"rc1879_{name}_additions.json"
    write(target, dict(rankings=[list(items) for items in additions]))
    return original, winner_only, repaired, dict(
        add_file=pin(target), selected=selected["index"], schedules=per_schedule,
        original_sizes=list(map(len, original)), winner_repaired_sizes=list(map(len, winner_only)),
        repaired_sizes=list(map(len, repaired)), new_sizes=list(map(len, additions)))


def stage1():
    begin("stage1")
    assert read(OUT / "rc1879_stage0.json")["status"] == "PASS"
    _, prepared, starts, packets, keys = intake()
    control = toys()
    check_clock()
    prior_cases = read(FLOOR / "if1878_stage2.json")["cases"]
    prior_singles = {(c["deck"], c["letters"][0]) for c in prior_cases
                     if c["group"] in ("a", "b") and c["supplied"] == 600 and c["status"] == "key found"
                     and c["reset_edits"] == c["plaintext_edits"] == []}
    assert len(prior_singles) == 11
    archived = archived_check.proposals()
    scores = {}
    for arm in ARMS:
        for tag in DECKS:
            name = label(arm, tag)
            selection = choose(starts[name].values())
            proposal = read(checked(selection["proposal"]))
            grades = row_grades(packets[tag], keys[tag], proposal["T"])
            assert grades["raw_wrong"] == archived[name]["wrong_rows"]
            if arm == "l1249":
                assert set(grades["equivalent_letters"]) == {x for deck, x in prior_singles if deck == tag}
            scores[name] = grades
    repairs = {}
    for tag in DECKS:
        check_clock()
        packet, truth = packets[tag], keys[tag]
        root = read(checked(prepared[tag]["domains"]))
        original, winner_only, repaired, stats = repair(packet, root, starts[label("l1249", tag)], tag)
        repairs[tag] = stats | dict(original_recall=pool_grade(packet, truth, original),
                                   winner_repaired_recall=pool_grade(packet, truth, winner_only),
                                   repaired_recall=pool_grade(packet, truth, repaired))
        print(tag, repairs[tag]["repaired_recall"], "new rows", sum(stats["new_sizes"]), flush=True)
    qualified = sum(row["repaired_recall"]["correct"] * 100 >= 98 * row["repaired_recall"]["total"]
                    for row in repairs.values())
    checkpoint("stage1", status="RECALL_BAR_MET" if qualified >= 2 else "RECALL_BELOW_BAR",
               toys=control, toy_comparisons=3 * len(control), original_scores=scores,
               repairs=repairs, decks_at_98_percent=qualified, cpu_seconds=cpu_seconds())


def freeze():
    check_clock()
    stage1_result = read(OUT / "rc1879_stage1.json")
    checkpoint("freeze", status="FROZEN_BEFORE_READER", reader=READER,
               code=[pin(Path(__file__)), pin(ROOT / "scripts/rc1879_moves.py")],
               dependencies=[pin(ARCHIVE / "FREEZE.json"), pin(FLOOR / "if1878_freeze.json")],
               checks=[pin(OUT / f"rc1879_stage{stage}.json") for stage in (0, 1)],
               deck_order=ORDER, supplied_letters=600, cpu_seconds_per_case=READER_CPU,
               schedule="At each frozen proposer start, hold all but the row under test fixed. "
                        "Add every L1249 row that permits a common reset across all supplied prefixes. "
                        "Union additions across the 19 starts after all historical shortlist entries.",
               shuffle="Reuse EN0 proposal order, repaired menus and the matched 1870 shuffle.",
               unchanged="Use the selected proposal, move scores, reader and limits from the L1249 arm.",
               row_credit="The original row or independent legal nine-message replay with only that row "
                          "changed and the original text and reset held.",
               key_credit="A legal nine-message replay with at least 98% planted letters. "
                          "Re-encryption with the returned key certifies every difference.",
               stage2_bar="At least two of three decks return qualifying keys, at least two show fewer "
                          "truly wrong rows than the 1870 L1249 proposal, and shuffle is keyless. "
                          "A capped case is unresolved and does not count as keyless.",
               recall_start_rule="Stop without a reader call if fewer than two decks reach 98% row recall.",
               reader_admitted=stage1_result["status"] == "RECALL_BAR_MET",
               optional="After all four reader cases, repeat FI0 with its unrepaired menus if time permits.",
               fresh="Only after a Stage 2 pass. One fresh L1249 deck under the same 600-letter protocol "
                     "from a public book audited against earlier use.")


def close_below_recall():
    check_clock()
    freeze_path = OUT / "rc1879_freeze.json"
    revision = confirm_pushed(freeze_path)
    frozen = read(freeze_path)
    for spec in frozen["code"] + frozen["dependencies"] + frozen["checks"]:
        verify(spec)
    precheck = read(OUT / "rc1879_stage0.json")
    result = read(OUT / "rc1879_stage1.json")
    assert result["status"] == "RECALL_BELOW_BAR" and not frozen["reader_admitted"]
    cases = {case: dict(status="not run", reader_cpu_seconds=0) for case in ORDER}
    stage2_result = checkpoint("stage2", status="CLOSED_AT_RECALL_BAR", freeze_commit=revision,
                               deck_order=ORDER, cases=cases, case_budget_cpu_seconds=READER_CPU,
                               reader_bar_evaluated=False, qualifying_keys=0, capped_cases=0,
                               reader_cpu_seconds=0, unrepaired_fi0="not run",
                               reason="Only one of three menus reached 98% row recall. "
                                      "The protocol required two before calling the reader.")
    checkpoint("stage3", status="CLOSED", fresh_deck="not run", reason="No Stage 2 pass")
    scratch = [verify(row["add_file"]) for row in result["repairs"].values()]
    measured_cpu = round(precheck["cpu_seconds"] + result["cpu_seconds"]
                         + stage2_result["reader_cpu_seconds"], 6)
    checkpoint("tracked_row", status="RECALL_BELOW_BAR", date=precheck["utc"][:10], step=1879,
               solver="Exact single-row replacements over the 1870 L1249 shortlists",
               solver_version=revision, frozen_reader=READER, supplied_letters=600, cards=83,
               supplied_sites=27, qualified_decks=result["decks_at_98_percent"],
               required_decks=2, repaired_recall={
                   deck: row["repaired_recall"] for deck, row in result["repairs"].items()},
               stage2_keys=0, stage2_reader_cases_run=0, fresh_deck="not run",
               budget=dict(hard_awake_seconds=10800, reader_cpu_seconds_per_case=READER_CPU,
                           worker_processes=1, reader_cpu_seconds_spent=0,
                           measured_stage0_and_stage1_cpu_seconds=measured_cpu),
               scratch_manifest=scratch, regenerate="~/eyeloop/venv/bin/python -B scripts/rc1879_run.py stage1")
    for spec in scratch:
        (ROOT / spec["path"]).unlink()
    (WORK / "rc1879_tmp").rmdir()
    WORK.rmdir()
    checkpoint("closeout", status="COMPLETE", freeze_commit=revision, reader_calls=0,
               fresh_draws=0, readable_new_texts=0, scratch_retained_bytes=0,
               scratch_removed_bytes=sum(spec["bytes"] for spec in scratch),
               measured_stage0_and_stage1_cpu_seconds=measured_cpu)


def main():
    environment(WORK / "rc1879_tmp")
    action, = sys.argv[1:]
    {"stage0": stage0, "stage1": stage1, "freeze": freeze, "close-below-recall": close_below_recall}[action]()


if __name__ == "__main__":
    main()
