"""Prepare clamped packets and matched twins, and grade sealed certificates."""
from collections import Counter
from pathlib import Path

from fm1577_common import ROOT, encrypt, read, replay, seen_entries, write
from sc1409_replay_io import pin
from wl1585_runtime import ARCHIVE, OLD, OUT, WORK

TRUE = {"en0": "stride-01", "en1": "stride-11", "fi1": "floor-01-rev"}
FLOOR = "floor-00"


def relpin(path):
    return pin(Path(path).relative_to(ROOT))


def layouts():
    return {row["id"]: row["readers"] for row in read(ARCHIVE / "LAYOUTS.json")}


def clamped(case, layout):
    return read(OLD / "inputs" / f"{case}.json") | {"sites": layouts()[layout]}


def counter_stats(packet):
    per_message = [sum(a == b for a, b in zip(line, line[1:])) for line in packet["ciphertext"]]
    return dict(total=sum(per_message), per_message=per_message)


def twins():
    receipts = {}
    for case in ("en0", "en1"):
        original = clamped(case, TRUE[case])
        floor = layouts()[FLOOR]
        key = read(OLD / "answers" / f"{case}.json")
        assert key["layout"] == TRUE[case] and key["readers"] == original["sites"]
        assert replay(original, key, "W4") == 9
        twin = original | {"sites": floor, "ciphertext": encrypt(key["plaintext"], key["q"], key["T"], floor)}
        twin_key = key | {"readers": floor, "layout": FLOOR}
        assert replay(twin, twin_key, "W4") == 9
        path = OUT / f"TWIN_{case.upper()}.json"
        key_path = WORK / "answers" / f"{case}-floor.json"
        write(path, twin)
        write(key_path, twin_key)
        receipts[case] = dict(packet=relpin(path), evaluator=relpin(key_path), replayed_messages=9,
                              prior_packet=relpin(OLD / "inputs" / f"{case}.json"),
                              prior_answer=relpin(OLD / "answers" / f"{case}.json"),
                              adjacent_repeats=counter_stats(twin),
                              original_adjacent_repeats=counter_stats(original),
                              ciphertext_changes=sum(x != y for orig, alt in
                                                     zip(original["ciphertext"], twin["ciphertext"], strict=True)
                                                     for x, y in zip(orig, alt, strict=True)),
                              glyph_histogram=dict(sorted(Counter(sum(twin["ciphertext"], [])).items())))
    return receipts


def grade(packet, cert, truth):
    assert replay(packet, cert, "W4") == 9
    slots = seen_entries(truth, truth["readers"])
    matches = sum(cert["T"][x][d] == truth["T"][x][d] for x, d in slots)
    names = sum(x == y for x, y in zip(cert["q"], truth["q"], strict=True))
    same_layout = cert["readers"] == truth["readers"]
    same_text = cert["plaintext"] == truth["plaintext"]
    return dict(replayed_messages=9, visible_matches=matches, visible_entries=len(slots), reset_matches=names,
                same_layout=same_layout, whole_text=same_text,
                full_key=same_layout and names == packet["n"] and cert["T"] == truth["T"],
                passes=same_layout and names == packet["n"] and matches == len(slots) and same_text)
