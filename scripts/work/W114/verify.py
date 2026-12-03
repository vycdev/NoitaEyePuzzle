"""Rebuild the released synthetic packets and verify cross-receipt totals and pins."""

import argparse
import hashlib
import json
import random
import time

from extend import (
    HISTORICAL, OVERLAP, RESULTS, ROOT, SETTINGS, W012,
    Placement, audit_menu, direct_types, full_body, inventory, windows_from,
)
from independent import equal_pairs, no_double


RECEIPTS = ("extension", "ablation", "conditioned", "census", "boundary", "stress_census",
            "full_source", "transfer")


def data(language, stem):
    path = RESULTS / f"{stem}_{language}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def check_input_pins(reports, allowed):
    checked = {}
    for report in reports:
        for path, digest in report["inputs"].items():
            assert path in allowed
            if path not in checked:
                content = (ROOT / path).read_bytes()
                checked[path] = {"sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content)}
            assert digest == checked[path]
    return checked


def chart_packets(rows, alphabet, rng):
    observed = {}
    physical_bodies = 0
    slots = inventory(alphabet)
    for arm, bodies in (("copy", (rows["truth"],) * 2),
                        ("unrelated", rows["alternative"]["sources"])):
        hosts = rows["carriers"] if arm == "copy" else rows["alternative"]["carriers"]
        assert hosts[0][14:16] != hosts[1][14:16] and hosts[0][16:] != hosts[1][16:]
        streams = []
        for row, host in zip(bodies, hosts):
            names = rng.sample(range(len(slots)), len(slots))
            slots_to_glyphs = dict(zip(slots, names))
            symbols = direct_types(full_body(Placement(**row), host))
            streams.append(tuple(slots_to_glyphs[symbol] for symbol in symbols))
            assert len(symbols) == 64 and no_double(streams[-1])
            physical_bodies += 1
        observed[arm] = windows_from(streams)
        if arm == "copy":
            observed["displaced"] = windows_from(streams, right_shift=1)
    assert observed == {arm: tuple(map(tuple, windows)) for arm, windows in rows["observations"].items()}
    return physical_bodies


def check_sources(language, primary):
    placements, alphabet = audit_menu(language, ROOT / W012.CORPORA[language])
    early = {row.text for row in placements if row.rune <= 25}
    menu = set(placements)
    chart_rng = random.Random({"EN": 114003, "FI": 114103}[language])
    ordered_alphabet = tuple(letter for letter in W012.ALPHABET if letter in alphabet)
    cohort = []
    bodies = 0
    for case in primary["fresh"]["cases"]:
        row = Placement(**case["truth"])
        assert row in menu and row.rune >= 26 and row.word == 0
        assert all(not row.overlaps(past) and row.text != past.text for past in cohort)
        cohort.append(row)
        others = tuple(Placement(**body) for body in case["alternative"]["sources"])
        assert all(p in menu and p.text != row.text for p in others)
        assert not others[0].overlaps(others[1]) and others[0].text[OVERLAP] != others[1].text[OVERLAP]
        assert all(host in early for host in (*case["carriers"], *case["alternative"]["carriers"]))
        target = equal_pairs(direct_types(row.text)[OVERLAP])
        assert all(equal_pairs(direct_types(p.text)[OVERLAP]) == target for p in others)
        fields = case["grades"]
        assert fields["copy"]["both"]["singleton"] == row.text
        assert all(f["both"]["candidates"] == 0 for arm, f in fields.items() if arm != "copy")
        bodies += chart_packets(case, ordered_alphabet, chart_rng)
    return len(placements), len(cohort), bodies, ordered_alphabet


def check_cross_receipts(primary, ablation, control, census, boundary, stress, full, transfer, alphabet):
    original = primary["historical"]["summary"]["survivors"]
    assert original == stress["summary"]["historical"]["survivors"]
    assert list(original[name] for name in SETTINGS) == [ablation["summary"]["pooled_survivors"][i]
                                                        for i in (0, 15, 240, 255)]
    exact = control["summary"]["22"]
    assert exact["pairs"] == sum(case["eligible_pairs"] for case in primary["fresh"]["cases"])
    assert exact["meets_2_in_24_rule"] is True and control["summary"]["28"]["supported"] == 0
    first_word_clean = census["cohort_sizes"]["clean"]
    assert first_word_clean == boundary["natural_28_cell_null"]["clean_line_starts"] == stress["clean_truth_placements"]
    total = sum(row["relation"] == "different_source" for case in boundary["boundary"] for row in case["rows"])
    assert total == original["both"]
    for case in boundary["boundary"]:
        for row in case["rows"]:
            if row["full_chart_witness"] is None:
                assert row["allowed_carrier_assignments"][-1] == 0
                continue
            for witness, observed in zip(row["full_chart_witness"], case["actual_32_cell_observations"]):
                assert witness["body_glyphs"][16:48] == observed and no_double(witness["body_glyphs"])
    assert stress["summary"]["all"]["survivors"]["both"] == full["summary"]["different_source_before"]
    assert full["summary"]["clean_truths"] == first_word_clean
    assert transfer["disjoint_stress"]["candidates"]["0"] == stress["summary"]["new"]["survivors"]["old"]
    assert transfer["disjoint_stress"]["candidates"]["255"] == stress["summary"]["new"]["survivors"]["both"]
    assert transfer["null_means"]["255"] == exact["settings"]["both"]["singleton"]["mean_exact"]
    alias_bodies = 0
    slots = inventory(alphabet)
    for case in full["cases"]:
        for row in case["candidates"]:
            if row["witness"] is None:
                assert row["carrier_assignments"] == 0
                continue
            for witness, observed in zip(row["witness"], case["observations"]):
                chart = dict(zip(slots, witness["chart_in_inventory_order"]))
                assert set(chart.values()) == set(range(len(slots)))
                source = Placement(**witness["source"])
                stream = direct_types(full_body(source, witness["carrier"]))
                rebuilt = [chart[item] for item in stream]
                assert rebuilt[16:48] == observed and rebuilt == witness["body_glyphs"] and no_double(rebuilt)
                alias_bodies += 1
    assert alias_bodies == 2 * (full["summary"]["same_source_alternative_after"] + full["summary"]["different_source_after"])
    return total, alias_bodies


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    language = args.language
    began, clock = W012.utc(), time.perf_counter()
    reports = [data(language, stem) for stem in RECEIPTS]
    def relative(path):
        return path.relative_to(ROOT).as_posix()

    allowed = {W012.CORPORA[language], *(relative(RESULTS / f"{stem}_{language}.json") for stem in RECEIPTS),
               *(relative(HISTORICAL / f"{stem}.json") for stem in ("clean_false_copies", "primary", "registration"))}
    checked = check_input_pins(reports, allowed)
    sizes = {relative(RESULTS / f"{stem}_{lang}.json"): (RESULTS / f"{stem}_{lang}.json").stat().st_size
             for stem in RECEIPTS for lang in ("EN", "FI")}
    assert max(sizes.values()) < 2**20 and sum(sizes.values()) < 5 * 2**20
    placements, plants, bodies, alphabet = check_sources(language, reports[0])
    residual_pairs, alias_bodies = check_cross_receipts(*reports, alphabet)
    print(language, {"start": began, "end": W012.utc(), "seconds": time.perf_counter() - clock,
                     "independent_placements": placements, "replayed_seeded_plants": plants,
                     "replayed_64_cell_bodies": bodies, "validated_input_pins": len(checked),
                     "historical_joint_residual_pairs": residual_pairs, "full_source_alias_bodies": alias_bodies, "result_bytes": sum(sizes.values()),
                     "largest": max(sizes.values())}, flush=True)


if __name__ == "__main__":
    main()
