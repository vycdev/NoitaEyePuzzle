"""Check whether the existing FA menu union can represent the planted text."""

from time import process_time

import am1894_run as run
from ft1578_runtime import environment, read
from lw1780_layout import physical
from rc1879_moves import equivalent_row, row_grades
from se1731_panel import checked
from wr1784_rule import bans


def main():
    """Evaluator only. Try exact rows first, then replay-preserving substitutes."""
    run.begin("MENU_WITNESS")
    pilot = read(run.receipt("FA-480"))
    assert pilot is not None and read(run.receipt("STAGE3")) is not None
    fa = read(run.receipt("INPUTS"))["decks"]["FA"]
    packet = run.expose.load(fa["frozen"]["480"]["packet"])
    truth = run.expose.load(fa["truth"])
    archived = read(run.receipt("ARCHIVE_PROPOSALS"))["menus"][run.RUN_A]
    selected = read(checked(archived["selection"]["proposal"]))
    wrong = row_grades(packet, truth, selected["T"])["wrong_letters"]
    assert set(wrong) <= set(run.weak_rows(packet, run.check_mask(fa["frozen"]["480"]))["flagged"])
    joint_rows = [truth["T"][x] if x in wrong else row for x, row in enumerate(selected["T"])]
    try:
        joint_replay = physical(packet, truth | {"T": joint_rows}, frozen_law=False)
    except AssertionError:
        joint_replay = None
    entries = [dict() for _ in range(packet["a"])]
    for item in archived["rows"]:
        for x, rows in enumerate(read(checked(item["proposal"]))["rankings"]):
            for row in rows:
                entries[x].setdefault(tuple(row), item["index"])
    known = bans(packet["crib"], packet["ciphertext"], packet["a"])
    missing = [x for x, row in enumerate(truth["T"]) if tuple(row) not in entries[x]]
    witness = truth | {"T": truth["T"].copy()}
    replacements = {}
    blocked = None
    reason = None
    attempts = 0
    deadline = process_time() + 90
    for x in missing:
        for row, start in entries[x].items():
            if process_time() >= deadline or run.remaining() <= run.RESERVE:
                blocked, reason = x, "CAP"
                break
            attempts += 1
            if equivalent_row(packet, witness, x, row, known[x]):
                replacements[x] = dict(original_start=start,
                                       edits=[[i, new] for i, (old, new) in enumerate(
                                           zip(witness["T"][x], row, strict=True)) if old != new])
                witness["T"][x] = list(row)
                break
        else:
            blocked, reason = x, "NO_GREEDY_REPLACEMENT"
        if blocked is not None:
            break
    replay = None
    if blocked is None:
        assert all(tuple(row) in entries[x] for x, row in enumerate(witness["T"]))
        replay = physical(packet, witness, frozen_law=False)
    run.checkpoint("MENU_WITNESS", status="EXACT_TEXT_WITNESS" if replay else reason,
                   scope="Opened evaluator check after the reader and never supplied to it.",
                   exact_planted_rows_absent=missing, attempts=attempts, replacements=replacements,
                   blocked_row=blocked, replay=replay,
                   witness_sha256=run.expose.digest(witness) if replay else None,
                   joint_release=dict(rows=wrong, replay=joint_replay,
                                      witness_sha256=run.expose.digest(truth | {"T": joint_rows})
                                      if joint_replay else None))


if __name__ == "__main__":
    environment(run.WORK / "tmp")
    main()
