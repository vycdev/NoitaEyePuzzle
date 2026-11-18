"""Check that each opened plant's true key survived the frozen crib filter."""

import struct

from op1410_common import (
    R, bankread, check_pin, checkpoint, inverse, prefix, read, study_inputs, verified_answer,
)


def audit(tag, stage, specs):
    sealed = read(R / f"SEALED_{tag}.json")
    packet = read(check_pin(specs["packet"]))
    key = verified_answer(packet, specs["answer"])["key"]
    n, a = packet["n"], packet["a"]
    states, edges, observations = prefix(packet)
    moves = [[(v + 1) % n for v in row] for row in key["T"]]
    decks = [key["q"]] + [None] * (states - 1)
    for parent, child, x in edges:
        assert decks[parent] is not None and decks[child] is None
        decks[child] = [decks[parent][site] for site in moves[x]]
    assert all(decks[state][site] == y for state, site, y in observations)
    domains = check_pin(sealed["prefilter"]["domains"])
    masks = [v for (v,) in struct.iter_unpack("<I", domains.read_bytes())]
    actual = [v for perm in moves + decks for row in (perm, inverse(perm)) for v in row]
    assert len(actual) == len(masks)
    missing_cells = [i for i, (value, mask) in enumerate(zip(actual, masks, strict=True))
                     if mask & (1 << value) == 0]
    assert not missing_cells, (tag, missing_cells)
    bank_path = check_pin(sealed["prefilter"]["bank"])
    bank = bankread(bank_path)
    assert all(tuple(row) in group for row, group in zip(key["T"], bank, strict=True))
    return dict(case=tag, stage=stage, compatible_cells=len(actual), complete_key_in_bank=True,
                domains=sealed["prefilter"]["domains"], bank=sealed["prefilter"]["bank"])


def main():
    results = []
    for tag, specs in study_inputs().items():
        stage = 3 if tag == "EN_c" else 4
        if (R / f"SEALED_{tag}.json").exists():
            results.append(audit(tag, stage, specs))
    checkpoint("ROOT_AUDIT", cases=results)


if __name__ == "__main__":
    main()
