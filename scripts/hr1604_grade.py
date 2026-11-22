"""Evaluate a sealed plant without exposing answer values to the search."""

import ctypes
from pathlib import Path
import sys

from fm1577_common import decrypt, encrypt, legal
from fm1577_worker import limit_reads
from hr1604_runtime import OLD, OUT, PLANTS, REF, ROOT, UNSAT, checked, read, write


def verify(packet, readers, text, q, rows):
    n = packet["n"]
    assert len(readers) == len(set(readers)) == len(rows) == packet["a"]
    assert all(0 <= site < n for site in readers) and sorted(q) == list(range(n))
    assert all(legal(row, x, readers, "W4", n) for x, row in enumerate(rows))
    assert len(text) == len(packet["crib"]) == len(packet["ciphertext"]) == 9
    assert all(type(x) is int and 0 <= x < len(readers) for body in text for x in body)
    for body, crib, cipher in zip(text, packet["crib"], packet["ciphertext"], strict=True):
        assert len(body) == len(crib) == len(cipher)
        assert all(known is None or known == x for known, x in zip(crib, body, strict=True))
    assert encrypt(text, q, rows, readers) == packet["ciphertext"]
    assert decrypt(packet["ciphertext"], q, rows, readers) == text


def main(output, plant, mode, packet_path, seal_path):
    assert plant in PLANTS
    answer_path = OLD / "answers" / f"{plant}.json"
    history = REF / "PLANTS.json"
    layout_path = REF / "LAYOUTS.json"
    seal = read(seal_path)
    certificates = {ROOT / item["certificate"]["path"] for item in seal.get("certificates", [])}
    limit_reads([output, output.with_suffix(".json.tmp"), packet_path, answer_path, history,
                 layout_path, *certificates])
    checked(packet_path, seal["packet"])
    archive = read(history)["cases"][plant]
    checked(answer_path, archive["answer"])
    packet, answer = read(packet_path), read(answer_path)
    family = {row["id"]: row["readers"] for row in read(layout_path)}
    assert family[answer["layout"]] == answer["readers"]
    verify(packet, answer["readers"], answer["plaintext"], answer["q"], answer["T"])
    if mode == "layout":
        status = seal["layout_status"][answer["layout"]]
        write(output, dict(status="UNSOUND" if status in UNSAT else "PASS", archived_key_messages=9,
                           excluded=status in UNSAT, refuter_completed=status == "ROOT_COMPLETE"))
        return
    assert mode == "score"
    graded = []
    pick = seal["pick"]
    for item in seal["certificates"]:
        path = ROOT / item["certificate"]["path"]
        checked(path, item["certificate"])
        key = read(path)
        assert key["readers"] == family[item["layout"]]
        verify(packet, key["readers"], key["plaintext"], key["q"], key["T"])
        residuals = [[m, i, a, b]
                     for m, (known, solved) in enumerate(zip(answer["plaintext"], key["plaintext"], strict=True))
                     for i, (a, b) in enumerate(zip(known, solved, strict=True)) if a != b]
        total = sum(map(len, key["plaintext"]))
        assert total == 1027
        graded.append(dict(certificate=item["certificate"], layout=item["layout"],
                           correct=total-len(residuals), residuals=residuals,
                           selected=(pick is not None and item["certificate"] == pick),
                           encrypt_messages=9, decrypt_messages=9,
                           equivalent=True))
    selected = [row for row in graded if row["selected"]]
    assert len(selected) == int(pick is not None)
    correct = selected[0]["correct"] if selected else None
    write(output, dict(status="PASS", qualifies=correct is not None and correct >= 1007,
                       picked_correct=correct, best_correct=max((row["correct"] for row in graded), default=None),
                       planted_layout=answer["layout"], planted_key_replayed_messages=9, grades=graded))


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, _, plant, mode, packet, seal = sys.argv[1:]
    main(Path(output), plant, mode, Path(packet), Path(seal))
