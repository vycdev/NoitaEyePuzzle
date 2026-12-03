"""Reconstruct the archived W129 decisions from compact integer receipts."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

from phase import ATLAS, NAMES, PERIODS
from run import NOTE, OUT


def excess(components):
    a, b, c, d = components
    return Fraction(a, b) - Fraction(c, d)


def check_row(row):
    for label, components in row["components"].items():
        assert excess(components) == Fraction(*row["scores"][label])
    if "menu" in row:
        selected = min(zip(PERIODS, row["menu"]), key=lambda item: (-excess(item[1]), item[0]))
        assert selected[0] == row["nomination"]
    p = row["nomination"]
    losses = row["fold"]["losses"]
    assert row["fold"]["periods"] == [p, 2 * p]
    assert row["fold"]["winner"] == (p if losses[0] <= losses[1] else 2 * p)


def check_verdict(row, tail_numerators, denominator):
    if max(tail_numerators) * 20 > denominator:
        return "NOTHING"
    if (row["fold"]["winner"] != row["nomination"] or
            min(excess(row["components"][region]) for region in ("early", "late")) <= 0):
        return "UNCLEAR"
    return "SIGNAL"


def calibration():
    receipt = json.loads((OUT / "calibration.json").read_text())
    protocol = NOTE.read_text().split("## Test as fixed before running")[1].split("## What was run")[0]
    assert receipt["settings"]["protocol"] == sha256(protocol.encode()).hexdigest()
    assert receipt["settings"]["atlas"] == sha256(ATLAS.read_bytes()).hexdigest()
    for name, digest in receipt["settings"]["scripts"].items():
        assert sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() == digest
    tally = Counter()
    for entry in receipt["entries"]:
        truth = entry["period"]
        row = entry["plant"]["observed"]
        p, q = row["fold"]["periods"]
        selected = row["fold"]["winner"]
        eligible = set(range(truth, 81, truth)) & {p, q}
        tally["nomination_correct"] += p % truth == 0
        tally["fold_correct"] += bool(eligible) and selected == min(eligible)
        tally["exact_fundamental"] += selected == truth
        tally["direct_fold_correct"] += entry["direct_fold"]["winner"] == truth
        for arm, name in (("plant", "plant_flags"), ("no_clock", "control_flags")):
            packet = entry[arm]
            row = packet["observed"]
            check_row(row)
            tails = []
            for ref in packet["references"].values():
                assert ref["simulations"] == 399
                assert sum(ref["nomination_histogram"].values()) == 399
                tails.append(ref["at_least_observed"] + 1)
                assert ref["tail"] == tails[-1] / 400
            assert check_verdict(row, tails, 400) == packet["verdict"]
            tally[name] += packet["verdict"] == "SIGNAL"
    assert tally == receipt["summary"]
    print("Calibration", dict(tally))


def eyes():
    receipt = json.loads((OUT / "eye.json").read_text())
    row = receipt["observed"]
    check_row(row)
    target = excess(row["components"]["test"])
    tails = {}
    for arm, ref in receipt["references"].items():
        values = []
        for draw in ref["draws"]:
            check_row(draw)
            values.append(excess(draw["components"]["test"]))
        assert len(values) == ref["simulations"] == 399
        tail = 1 + sum(value >= target for value in values)
        assert tail == ref["at_least_observed"] + 1 and ref["tail"] == tail / 400
        tails[arm] = tail
    assert check_verdict(row, list(tails.values()), 400) == receipt["verdict"]
    masked = dict(zip(NAMES, receipt["physical"]["masked_positions"]))
    print("Eye replay", receipt["verdict"], row["nomination"], tails, masked)


def stress(name):
    receipt = json.loads((OUT / f"{name}.json").read_text())
    groups = {}
    keys = receipt["grouping"]
    for item in receipt["rows"]:
        group = groups.setdefault(tuple(item[k] for k in keys), Counter())
        group["packets"] += 1
        nested = [excess(item["pair_counts"][r]) for r in ("early", "late")]
        assert sum(value > 0 for value in nested) == item["positive_sets"]
        signal = (max(item["tail_numerators"]) <= 20 and min(nested) > 0
                  and item["period"] == item["winner"])
        assert signal == (item["verdict"] == "SIGNAL")
        worse = item["losses"][2] < min(item["losses"][:2])
        assert worse == item["worse_than_blind"]
        group["flags"] += signal
        group["flags_both_losses_worse_than_blind"] += signal and worse
        group["positive_twice"] += min(nested) > 0
        if "direct_winner" in item:
            true_period = item["true_period"]
            alternatives = [p for p in (item["period"], 2 * item["period"]) if p % true_period == 0]
            group["direct_correct"] += item["direct_winner"] == true_period
            group["nominal_correct"] += item["period"] % true_period == 0
            group["local_correct"] += bool(alternatives) and item["winner"] == min(alternatives)
            group["exact_correct"] += item["winner"] == true_period
        if "transition_losses" in item:
            group["finer_correct"] += item["transition_losses"][1] < item["transition_losses"][0]
    for expected in receipt["summary"]:
        actual = groups[tuple(expected["settings"])]
        assert all(actual[key] == value for key, value in expected.items() if key != "settings")
    assert sum(group["packets"] for group in groups.values()) == receipt["completed"]
    print(name, receipt["completed"], "/", receipt["expected"])


def targeted(name):
    receipt = json.loads((OUT / f"{name}.json").read_text())
    assert receipt["completed"] == len(receipt["rows"])
    if name == "flat":
        from flat import summarize
        assert summarize(receipt["rows"]) == receipt["summary"]
        for item in receipt["rows"]:
            positive = sum(excess(item["pair_counts"][r]) > 0 for r in ("early", "late"))
            assert (item["verdict"] == "SIGNAL") == (positive == 2 and max(item["tail_numerators"]) <= 20
                                                    and item["period"] == item["winner"])
    if name == "nonzero17":
        from nonzero17 import summarize
        assert summarize(receipt["rows"]) == receipt["summary"]
        for item in receipt["rows"]:
            for model, sets in item["counts"].items():
                positive = all(excess(sets[region]) > 0 for region in ("early", "late"))
                tails = max(item["tail_numerators"][model].values())
                assert item["flags"][model] == (positive and tails <= 20 and item["fold"]["winner"] == 17)
    if name == "observable17":
        from observable17 import summarize
        assert summarize(receipt["rows"]) == receipt["summary"]
        for item in receipt["rows"]:
            gains = item["alternative"]["gain"]
            ok = (item["alternative"]["chosen"] != 1 and min(gains["early"], gains["late"]) > 0
                  and max(item["alternative_tail_numerators"].values()) <= 20)
            assert item["alternative_signal"] == ok
    if name == "cross_region":
        from cross_region import summarize
        assert summarize(receipt["rows"]) == receipt["summary"]
        for item in receipt["rows"]:
            assert item["components"][1::2] == [67, 1060]
            assert item["flag"] == (max(item["tail_numerators"].values()) <= 20)
    print(name, receipt["completed"], "/", receipt["expected"])


if __name__ == "__main__":
    calibration()
    if (OUT / "eye.json").is_file():
        eyes()
    for suite in ("harmonic", "transfer", "copy", "increments"):
        if (OUT / f"{suite}.json").is_file():
            stress(suite)
    for suite in ("flat", "nonzero17", "observable17", "cross_region"):
        if (OUT / f"{suite}.json").is_file():
            targeted(suite)
