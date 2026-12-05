"""Recheck the saved literal outputs and nesting relations across W337 receipts."""

import csv
import hashlib
import json
import re
from itertools import accumulate
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W337"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
PREFIX = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (PREFIX + "".join(chr(n) for n in range(32, 127) if chr(n) not in PREFIX))[:83]


def receipt(name):
    return json.loads((RESULTS / f"{name}.json").read_bytes())


def artifact(row):
    file = (ROOT / row["file"]).read_bytes()
    assert len(file) == row["bytes"] and hashlib.sha256(file).hexdigest() == row["sha256"]
    return json.loads(file)


def canonical_input():
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    native = json.loads((ROOT / "data/derived/messages.json").read_bytes())["messages"]
    panels = {name: [] for name in NAMES}
    middle = {}
    for row in rows:
        name, digits = row["message"], row["digits_base5"]
        triangle = native[name]["trigrams"][int(row["index"])]
        glyph = int(row["value"])
        physical_digits = "".join(str(native[name]["rows"][r][c]) for r, c in triangle["coordinates"])
        assert digits == physical_digits
        assert glyph == int(digits, 5)
        middle[glyph] = {"1": 0, "3": 1}.get(digits[1], 2)
        panels[name].append(glyph)
    return [panels[name][1:] for name in NAMES], middle


def cipher_from_observed_prefix(text, body, lookup, label):
    driver, order, frame = label.split("/")
    words = ("KOIPI", "SILMÄ", "SYDÄN") if order == "natural" else ("SILMÄ", "KOIPI", "SYDÄN")
    charts = [sorted(range(83), key=lambda r: (word.find(ALPHABET[r]) < 0, word.find(ALPHABET[r]), r))
              for word in words]
    trim = int(frame == "external")
    tape = body[trim:]
    first = lookup[body[0]] if trim else 2
    drivers = [t % 3 for t in range(len(tape))] if driver == "cyclic-feedback" else (
        [first] + [lookup[glyph] for glyph in tape[:-1]]
    )
    shifts = accumulate([0] + [1 if driver == "pupil-unit" else 1 + c % 5 for c in tape[:-1]])
    regenerated = [charts[s][(ALPHABET.index(p) + q) % 83] for p, q, s in zip(text, shifts, drivers)]
    return ([66] if trim else []) + regenerated


def check_literal(literal):
    stored = artifact(literal["bulk"])
    eye, lookup = canonical_input()
    packets = [("eye", eye, stored["eye"])]
    for arm, cohort in stored["ciphertext_controls"].items():
        packets.extend((arm, body, outputs) for body, outputs in zip(cohort, stored["controls"][arm]))
    replayed = 0
    for arm, bodies, outputs in packets:
        assert list(outputs) == literal["menu"]
        for label, texts in outputs.items():
            for body, text in zip(bodies, texts):
                assert cipher_from_observed_prefix(text, body, lookup, label) == body
                replayed += len(body)
    for label, selected in literal["selected_null_packets"].items():
        for arm, ids in selected.items():
            rankings = sorted(
                (-sum(len(re.findall("[A-Za-zÅÄÖ ]", body)) for body in setting[label]), i)
                for i, setting in enumerate(stored["controls"][arm], start=1)
            )
            assert [i for _, i in rankings[:2]] == ids
    return replayed


def thresholds(histogram):
    return [sum(count for level, count in histogram.items() if int(level) >= n) for n in range(10)]


def check_combined(receipts):
    total = receipts["cross_rows"]["clocks"]
    expanded = receipts["cross_rows"]
    cases = [expanded["eye"]] + [row for arm in expanded["control_tables"].values() for row in arm.values()]
    for case in cases:
        for modes in case.values():
            row_only, with_markers = modes["rows"], modes["rows-and-marker"]
            values = [thresholds(hist) for cut in modes.values() for scope in cut.values() for hist in scope.values()]
            assert all(row[0] == total for row in values)
            for scope in row_only:
                for sharing in row_only[scope]:
                    assert all(a <= b for a, b in zip(thresholds(row_only[scope][sharing]),
                                                     thresholds(with_markers[scope][sharing])))
            for cut in modes.values():
                named, general = cut["any-named-chart"], cut["any-uppercase-keyword"]
                for sharing in named:
                    assert all(a <= b for a, b in zip(thresholds(named[sharing]), thresholds(general[sharing])))
                for scope in cut.values():
                    assert all(a <= b for a, b in zip(thresholds(scope["one-phase"]),
                                                     thresholds(scope["shared-by-ordinal"])))

    restarted = receipts["restarts"]["eye"]
    for label, count in receipts["shared_rows"]["eye_subset_counts_by_size"].items():
        clock, frame, cuts, sharing = label.split("/")
        if sharing != "shared-by-ordinal":
            continue
        named = "row-pair" if cuts == "rows" else "row-and-both-marker"
        separate = restarted[f"{clock}/{frame}"]["66"]["named_marker_and_rows"][named]
        assert count[0] <= separate.count(0)
    return len(cases)


def check_original_clocks():
    from scripts.work.W337 import cross_rows

    eye, _ = canonical_input()
    native = json.loads((ROOT / "data/derived/messages.json").read_bytes())["messages"]
    tagged, seams = [], []
    for name, body in zip(NAMES, eye):
        triangles = native[name]["trigrams"][1:]
        tagged.append(tuple(c + 83 * (cell["type"] == "down") for c, cell in zip(body, triangles)))
        seams.append([i for i in range(1, len(triangles))
                      if triangles[i]["row_pair"] != triangles[i - 1]["row_pair"]])
    tapes, _, plans = cross_rows.segment_layout(tagged, [], seams)
    record = receipt("shared_rows")["eye_subset_counts_by_size"]
    clocks = {"feedback": tuple(1 + (tag % 83) % 5 for tag in range(166)), "unit": (1,) * 166}
    checks = 0
    for clock, steps in clocks.items():
        masks = [cross_rows.segment_mask(tape, steps) for tape in tapes]
        for (frame, cuts), plan in plans.items():
            measured = cross_rows.measure(plan, masks, False)
            for sharing in cross_rows.SHARED:
                counts = record[f"{clock}/{frame}/{cuts}/{sharing}"]
                expected = max((i for i, count in enumerate(counts, start=1) if count), default=0)
                assert measured["any-uppercase-keyword", sharing] == expected
                checks += 1
    return checks


def check_triples(record):
    observed = record["observed"]
    plan = record["planned_per_arm"]
    hits = {}
    seen = set()
    for arm, cohort in record["fresh_controls"].items():
        assert [row["case"] for row in cohort] == list(range(1, len(cohort) + 1))
        assert len(cohort) <= plan
        hits[arm] = 0
        for row in cohort:
            assert row["seed"] not in seen
            seen.add(row["seed"])
            if row["statistic"] >= observed:
                assert row["physical_replay"]
                hits[arm] += 1
    if record["stopped"] in hits:
        assert hits[record["stopped"]] == 2
    return len(seen)


def main():
    names = ("literal", "support", "pupil_clocks", "restarts", "doubles", "naming", "steering",
             "shared_rows", "cross_rows", "triples")
    receipts = {name: receipt(name) for name in names}
    replayed = check_literal(receipts["literal"])
    combined_cases = check_combined(receipts)
    clock_checks = check_original_clocks()
    fresh_checked = check_triples(receipts["triples"])
    artifact(receipts["doubles"]["draw_receipt"])
    sizes = [(RESULTS / f"{name}.json").stat().st_size for name in names]
    assert max(sizes) < 1024**2 and sum(sizes) < 5 * 1024**2
    print(f"Verified {replayed} saved canonical glyphs, 48 selected null packets, "
          f"{combined_cases} combined-menu nesting receipts, {clock_checks} original-clock overlaps, "
          f"{fresh_checked} fresh triple-control records, and {sum(sizes)} compact bytes.")


if __name__ == "__main__":
    main()
