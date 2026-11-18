"""Compare the repair solver with all compatible keys on both seven-card toys."""
from itertools import permutations
import sys

from lr1434_repair import awake, repair
from lr1434_score import Model
from nm1399_run import decrypt, encrypt, legal_row, physical
from sc1409_replay_io import parse, read, text_hash, write


def compatible_keys(case):
    cards = list(range(case.n))
    assert (case.n, case.a, case.names, case.moves) == (7, 2, {}, {0: cards})
    rows = [list(row) for row in permutations(cards)
            if legal_row(row, case.n, case.readers, 1)]
    first = {case.readers[crib[0]]: cipher[0]
             for crib, cipher in zip(case.crib, case.ciphertext, strict=True)}
    references = []
    for q in permutations(cards):
        if any(q[slot] != glyph for slot, glyph in first.items()):
            continue
        for row in rows:
            rows_t = [cards, row]
            try:
                text = decrypt(case.packet(), list(q), rows_t)
            except KeyError:
                continue
            if any(known is not None and known != x
                                   for crib, body in zip(case.crib, text, strict=True)
                                   for known, x in zip(crib, body, strict=True)):
                continue
            physical(case.packet(), {"q": q, "T": rows_t}, text)
            references.append({"q": list(q), "T": rows_t, "plaintext": text})
    return references


def planted_key(case):
    # Reproduce the synthetic 1409 toy generator and the 1426 short crop.
    text = [[0, 0, 1], [0, 0, 1], [0, 0, 1, 0], [0, 0, 1, 0], [0, 0, 1, 0, 1],
            [1, 0, 0], [1, 0, 0, 1], [1, 0, 0, 1], [1, 0, 0, 1, 0]]
    text = [line[:len(cipher)] for line, cipher in zip(text, case.ciphertext, strict=True)]
    key = dict(q=[2, 5, 1, 6, 0, 4, 3], T=[list(range(7)), [1, 2, 0, 3, 4, 5, 6]],
               plaintext=text)
    assert encrypt(case.packet(), key["q"], key["T"], text) == case.ciphertext
    return key


def is_in_window(base, other, released):
    return all(x == y or (m, i) in released for m, (a, b) in enumerate(zip(base, other, strict=True))
               for i, (x, y) in enumerate(zip(a, b, strict=True)))


def main():
    case_path, root_path, output, deadline = sys.argv[1:]
    case, root = parse(case_path), read(root_path)
    keys = compatible_keys(case)
    plant = planted_key(case)
    assert plant in keys
    model = Model(case)
    texts = {text_hash(k["plaintext"]): k["plaintext"] for k in keys}
    scores = {h: model.score(t) for h, t in texts.items()}
    score_optimum = max(scores.values())
    queries = []
    planted = {}
    for key in keys:
        for full in (False, True):
            result = repair(case, root, key, "REPAIR", float(deadline), full_width=full)
            final = result["witness"]
            physical(case.packet(), final, final["plaintext"])
            assert result["status"] == "NO_IMPROVEMENT"
            assert not full or result["final_S"] == score_optimum
            for window in result["windows"]:
                base = texts[window["start_sha256"]]
                released = set(map(tuple, window["released"]))
                expected = {h: scores[h] for h, t in texts.items()
                            if is_in_window(base, t, released)}
                assert window["stop"] in ("EXHAUSTED", "EMPTY")
                assert window["fillings"] == len(expected)-1
                assert window["final_S"] == max(expected.values())
            queries.append(dict(full_width=full, windows=len(result["windows"]),
                                accepted=len(result["accepted"]), start=result["start_sha256"],
                                final=text_hash(final["plaintext"]), start_S=result["start_S"],
                                final_S=result["final_S"]))
            if key == plant:
                row = queries[-1]
                kept = row["start"] == row["final"]
                assert kept or row["final_S"] > row["start_S"]
                planted["full_width" if full else "scheduled"] = row | {"kept": kept}
    write(output, dict(keys=len(keys), distinct_texts=len(texts), exhaustive_scores=scores,
                       full_width_optimum=score_optimum, planted=planted, queries=queries,
                       checked_windows=sum(row["windows"] for row in queries)))


if __name__ == "__main__":
    main()
