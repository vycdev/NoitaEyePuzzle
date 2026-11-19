"""Measure the supplied-prefix effect when all nine plant openings are available."""

from collections import Counter
from hashlib import sha256
import json
import random
import sys

from lb1394_common import PREFIXES
from rm1478_pilot import bank_by_length, compare
from tc1481_packets import OLD, alphabet, encode, geometry, key_draw, old_source_text, positions
from tc1481_run import OUT, PYTHON, clock, one_child, pin, read, write
from tc1481_stages import CONTRAST_SEED, LENGTHS


def child():
    """Regenerate the same four open synthetic draws, with an expanded mask."""
    banks = bank_by_length()
    book_rows = read(f"{OLD}/SOURCES.json")["books"]
    expected = read(OUT/"PREFIX_CONTRAST.json")["rows"]
    rng = random.Random(CONTRAST_SEED)
    small_seed = 14810620261119
    small_rng = random.Random(small_seed)
    rows = {}
    for k, book_index in enumerate((0, 1, 4, 5)):
        w = geometry()[(0, 3, 4, 9)[k]]
        coords = positions(w)
        text = old_source_text(book_rows[book_index])
        starts = [rng.randrange(len(text)-length+1) for length in LENGTHS]
        plain = [alphabet(text[s:s+length]) for s, length in zip(starts, LENGTHS, strict=True)]
        b, s = coords[0]
        c, t = coords[1]
        phrase = plain[b][s:s+w["n"]]
        plain[c][t:t+w["n"]] = phrase
        cipher = encode(plain, key_draw(rng, 83, 27, True))
        small_cipher = encode(plain, key_draw(small_rng, 29, 27, True))
        negative = rng.sample([p for p in banks[w["n"]] if list(p) != phrase], 20)
        cutoffs = list(PREFIXES)
        for body, start in coords:
            cutoffs[body] = start
        frames = [row[:cutoffs[i]+(w["n"] if i in (b,c) else 0)] for i, row in enumerate(cipher)]
        small_frames = [row[:cutoffs[i]+(w["n"] if i in (b,c) else 0)]
                        for i, row in enumerate(small_cipher)]
        known = {(i, u): a for i in range(9) for u, a in enumerate(plain[i][:cutoffs[i]])}
        for j, p in enumerate([phrase, *negative]):
            label = f"contrast_{k}_{j:02}"
            assert sha256(bytes(p)).hexdigest() == expected[label]["crib_sha256"]
            rows[label] = dict(case=k, category="true" if j == 0 else "wrong", cutoffs=cutoffs,
                               hidden=compare(frames, {}, *coords, p, 83),
                               supplied=compare(frames, known, *coords, p, 83),
                               smaller_hidden=compare(small_frames, {}, *coords, p, 29),
                               smaller_supplied=compare(small_frames, known, *coords, p, 29))
    print(json.dumps({"rows": rows, "cases": 4, "smaller_deck_seed": small_seed}, sort_keys=True), flush=True)


def run():
    clock("expanded_prefix_contrast_before")
    result = one_child("expanded_prefix_contrast", [PYTHON, "-B", __file__, "child"], 90)
    trial_rows = result.get("rows", {})
    wrong = [row for row in trial_rows.values() if row["category"] == "wrong"]
    true = [row for row in trial_rows.values() if row["category"] == "true"]
    assert len(wrong) == 80 and len(true) == 4
    assert all(row[k] is None for row in true for k in ("supplied", "smaller_supplied"))
    result.update(
        same_cases_and_candidates=pin(OUT/"PREFIX_CONTRAST.json"),
        wrong_refuted={arm: sum(r[arm] is not None for r in wrong)
                       for arm in ("supplied", "hidden", "smaller_supplied", "smaller_hidden")},
        supplied_refutation_kinds=dict(Counter(row["supplied"] for row in wrong if row["supplied"])),
        raw_eye_reads=0,
        role="Supplemental exact equality contrast with both host prefixes and seven fixed "
             "non-host opening lengths supplied. The same source draws with newly generated "
             "29-card keys calibrate deck size. Pilot scoring uses no supplied prefixes.",
    )
    write(OUT/"PREFIX_OPENINGS.json", result)
    clock("expanded_prefix_contrast_after", wrong_refuted=result["wrong_refuted"])


if __name__ == "__main__":
    if sys.argv[1:] == ["child"]:
        child()
    else:
        run()
