"""Freeze and run the matched first-glyph framing power pilot."""

import argparse
from itertools import product
from time import process_time

from ft2105_exact import stage0, stage1
from ft2105_model import (BOOK_PROTOCOL, LANGUAGES, N, SIZES, book, check_geometry,
                          draw_key, encrypt_checked, layout, paired_sheet, use_book_inputs)
from ft2105_runtime import (LAYOUT, OUT, ROOT, WORK, begin, checkpoint,
                            pin, read, write)
from ft2105_stat import WEIGHTS, check_dp, frame_rank

REPEATS = 10
CELLS = tuple(product(LANGUAGES, SIZES))
REQUIRED_CELLS = 4
PROTOCOL = OUT / "FREEZE_V2.json"


def freeze():
    assert read(OUT / "STAGE1.json")["status"] == "COMPLETED"
    if not (OUT / "STAGE2_START.json").exists():
        begin("STAGE2")
    begin("STAGE2_V2")
    start = process_time()
    verify = [ROOT / "scripts" / f"{name}.py" for name in (
        "ft2105_model", "ft2105_stat", "ft2105_run", "ft2105_runtime", "ft2105_exact",
        "cd1917_intake", "el1774_model", "fm1577_common", "hi1827_sources",
        "nj1775_model", "ra1941_model", "wl2011_cases")]
    pins = list(map(pin, [*verify, LAYOUT, BOOK_PROTOCOL]))
    checkpoint(
        PROTOCOL.stem, status="FROZEN", books=use_book_inputs(), pins=pins,
        geometry=layout(), cells=CELLS, pairs_per_cell=REPEATS, gap_weights=WEIGHTS,
        prior_freeze=pin(OUT / "FREEZE.json"),
        amendment="The original cohort aborted during generation at its full-inventory assertion after retaining 19 pairs. No cohort counts or outcomes were reviewed. The replacement explicitly conditions on full shared-suffix inventory before either set of first glyphs is assigned, with disjoint seeds and the original statistic and decision rule.",
        stage0_only_fixture_precedes_freeze=True,
        sheet_rule="83 cards, shared reset per arm, 27 separated sites, plus-one advance then exact-size space-only derangement. Condition on the universal no-double guard. The published opening tree and all nine body lengths match.",
        book_rule="Alternate two preselected public books per language, using disjoint halves of their normalized interior for pilot and confirmation. Source offsets and nine distinct weighted sentence-initial letters use independent labeled seeds.",
        null_rule="Within each pair the 1,027-glyph suffixes are byte-identical because every initial letter makes the same advance. Draw nine distinct outside labels without replacement from the 82 public label names other than the common successor, without consulting the deck.",
        statistic="For each distinct (clock, glyph) at clocks 2 through 12, add the corresponding integer weight if that glyph occurs among the nine first glyphs. Inclusive exact outside rank enumerates all 9-subsets by subset-sum DP. Gap weights are rounded 100*(82*P(second reader at gap | reader at zero)/27-1) for a uniform separated 83-cycle bank; closeness to pure advance is an early-clock approximation. Larger raw score favors inside.",
        decision={"inside_call": "exact outside upper tail <= 0.10 (inclusive)",
                  "outside_call": "complement",
                  "pilot_pass": "at least 8/10 inside and 9/10 outside in at least four cells, and the planted-effect check passes"},
        planted_effect="A legal Separator16 alternating-reader fixture repeats a reader to plant even-gap header matches. Compare with nine labels outside the entire fixture suffix. Require both intended classifications and strictly larger inside raw score. This checks the signal direction and implementation.",
        stage3_rule="Only after pilot pass, seal 10 fresh pairs per cell, 60 per arm. Score the pinned CSV once. Percentiles are pooled within-arm midranks. Call INSIDE if exact OUTSIDE tail <=.10, fresh OUTSIDE upper plus-one tail <=.05, and inside rank is in [5%,95%]. Call OUTSIDE if the classifier calls outside, fresh INSIDE lower plus-one tail <=.05 and outside rank is in [5%,95%]. Otherwise unresolved. All three are exploratory.",
        seed_scheme="First 128 bits of SHA-256 ft2105-v1/{phase}/{language}/{size}/{pair}/... with pilot-v2 and fresh-v2 phases, and at most 100 suffix-only inventory key retries. The inherited source builder and the planted-effect fixture have their own labels.",
        cpu_s=process_time() - start,
    )


def validate_freeze():
    frozen = read(PROTOCOL)
    for item in frozen["pins"]:
        assert pin(ROOT / item["path"]) == item
    assert frozen["gap_weights"] == {str(gap): weight for gap, weight in WEIGHTS.items()}
    return frozen


def planted_effect():
    check_dp()
    # Each ordinary reader is an even site. Put label q[2] at clock two
    # via reader 0, and among the encrypted first glyphs via reader 2.
    readers = list(range(0, 54, 2))
    key = draw_key(16, "effect", readers=readers)
    # A tiny local effect fixture. Repeat ordinary ranks at the early
    # clocks so the two-step sentinel supplies the expected asymmetry.
    body = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    initials = list(range(1, 10))
    text = [[initial, *body] for initial in initials]
    inside = encrypt_checked(text, key)
    body_glyphs = [row[1:] for row in inside]
    candidates = [g for g in range(N) if g not in body_glyphs[0]]
    outside = [[g, *row] for g, row in zip(candidates[:9], body_glyphs, strict=True)]
    assert all(row[0] != row[1] for row in outside)
    assert inside[0][0] == inside[0][2] and all(row[0] != row[1] for row in inside)
    a, b = frame_rank(inside), frame_rank(outside)
    write(WORK / "effect.json", {"inside": inside, "outside": outside, "key": key, "tokens": text})
    return {"inside": a, "outside": b,
            "pass": a["call"] == "INSIDE" and b["call"] == "OUTSIDE" and a["score"] > b["score"]}


def score_phase(phase, frozen):
    sources = {tag: book(spec) for tag, spec in frozen["books"].items()}
    result = []
    for lang, size in CELLS:
        for i in range(REPEATS):
            pair = paired_sheet(phase, lang, size, i, sources[f"{lang}{i % 2}"])
            artifact = WORK / phase / f"{lang}-{size}-{i}.json"
            write(artifact, pair)
            result.append({"language": lang, "size": size, "i": i, "sheet": pin(artifact),
                           "inside": frame_rank(pair["inside"]), "outside": frame_rank(pair["outside"])})
    return result


def stage2():
    start = process_time()
    frozen = validate_freeze()
    effect = planted_effect()
    scores = score_phase("pilot-v2", frozen)
    counts = {}
    for lang, size in CELLS:
        group = [p for p in scores if (p["language"], p["size"]) == (lang, size)]
        inside = sum(row["inside"]["call"] == "INSIDE" for row in group)
        outside = sum(row["outside"]["call"] == "OUTSIDE" for row in group)
        counts[f"{lang}-{size}"] = {"inside": inside, "outside": outside,
                                    "pass": inside >= 8 and outside >= 9}
    cells_passed = sum(row["pass"] for row in counts.values())
    success = effect["pass"] and cells_passed >= REQUIRED_CELLS
    checkpoint("STAGE2", status="PASS" if success else "POWER_MISS",
               freeze=pin(PROTOCOL), effect=effect,
               cells_passed=cells_passed, counts=counts, scores=scores,
               cpu_s=process_time() - start)


def placebo_percentile(target, values):
    less = sum(x < target for x in values)
    equal = values.count(target)
    return 100 * (less + equal / 2) / len(values)


def read_one_sheet(expected):
    import csv
    from hashlib import sha256
    from io import StringIO
    from fa2101_glyphs import ORDER

    path = ROOT / expected["path"]
    payload = path.read_bytes()
    assert sha256(payload).hexdigest() == expected["sha256"]
    lines = {body: [] for body in ORDER}
    for row in csv.DictReader(StringIO(payload.decode())):
        line = lines[row["message"]]
        glyph = int(row["value"])
        assert len(line) == int(row["index"]) and glyph == int(row["digits_base5"], 5)
        line.append(glyph)
    return list(lines.values())


def stage3():
    begin("STAGE3")
    start = process_time()
    frozen = validate_freeze()
    pilot = read(OUT / "STAGE2.json")
    assert pilot["freeze"] == pin(PROTOCOL)
    if pilot["status"] != "PASS":
        checkpoint("STAGE3", status="GATED", eye_parses=0, reason="Frozen pilot power rule", cpu_s=0)
        return
    rows = score_phase("fresh-v2", frozen)
    checkpoint("STAGE3_CONTROLS", status="SEALED", scores=rows, cpu_s=process_time() - start)
    expected = next(p for p in read(OUT / "STAGE0.json")["puzzle_hash_only"]
                    if p["path"] == "data/derived/trigrams.csv")
    puzzle = read_one_sheet(expected)
    check_geometry(puzzle, layout())
    result = frame_rank(puzzle)
    percentiles, tails = {}, {}
    target = result["score"]
    for arm in ("inside", "outside"):
        values = [row[arm]["score"] for row in rows]
        percentiles[arm] = placebo_percentile(target, values)
        extreme = sum(value <= target if arm == "inside" else value >= target for value in values)
        tails[arm] = (extreme + 1) / (len(values) + 1)
    verdict = "unresolved"
    if result["call"] == "INSIDE" and tails["outside"] <= .05 and 5 <= percentiles["inside"] <= 95:
        verdict = "inside"
    if result["call"] == "OUTSIDE" and tails["inside"] <= .05 and 5 <= percentiles["outside"] <= 95:
        verdict = "outside"
    checkpoint("STAGE3", status="EXPLORATORY", eye_parses=1, verdict=verdict, eye_score=result,
               percentiles=percentiles, tails=tails, cpu_s=process_time() - start)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    stages = {"intake": stage0, "exact": stage1, "freeze": freeze, "pilot": stage2, "read": stage3}
    cli.add_argument("stage", choices=stages)
    stages[cli.parse_args().stage]()


if __name__ == "__main__":
    main()
