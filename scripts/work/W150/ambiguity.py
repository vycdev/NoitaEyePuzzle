"""Construct competing full charts from the open two-crib witnesses."""

import itertools
from collections import Counter
from functools import lru_cache

import open_inventory
import prepare
import run

GENERATED = prepare.GENERATED
RESULTS = prepare.RESULTS


def width_witnesses(key, targets, alphabet):
    multiplicities = [Counter(window["glyphs"]) for window in targets]
    unknown = sorted({glyph for counts in multiplicities for glyph in counts if glyph not in key},
                     key=lambda glyph: (-sum(counts[glyph] for counts in multiplicities), glyph))
    weights = [(multiplicities[0][g], multiplicities[1][g]) for g in unknown]
    missing = [window["length"] - sum(counts[g] * len(key[g]) for g in counts if g in key)
               for window, counts in zip(targets, multiplicities)]
    spare_singles = len(alphabet) - sum(len(value) == 1 for value in key.values())
    suffix = [(0, 0)] * (1 + len(unknown))
    for i in range(len(unknown) - 1, -1, -1):
        a, b = suffix[i + 1]
        suffix[i] = a + weights[i][0], b + weights[i][1]

    @lru_cache(maxsize=None)
    def possible(i, a, b, singles):
        x, y = suffix[i]
        if singles < 0 or not (x <= a <= 3 * x and y <= b <= 3 * y):
            return False
        if i == len(unknown):
            return a == b == 0
        da, db = weights[i]
        return any(possible(i + 1, a - da * width, b - db * width, singles - (width == 1))
                   for width in (1, 2, 3))

    if not possible(0, *missing, spare_singles):
        return []
    choices = []
    for order in ((1, 2, 3), (3, 2, 1)):
        found = {}
        a, b = missing
        singles = spare_singles
        for i, glyph in enumerate(unknown):
            da, db = weights[i]
            width = next(n for n in order if possible(i + 1, a - da * n, b - db * n, singles - (n == 1)))
            found[glyph] = width
            a, b, singles = a - da * width, b - db * width, singles - (width == 1)
        assert a == b == 0
        if found not in choices:
            choices.append(found)
    return choices


def complete_chart(fixed, widths, alphabet, reverse):
    chart = dict(fixed)
    seen = set(chart.values())
    assert len(chart) == len(seen)
    values = sorted(alphabet, reverse=reverse)
    choices = {n: ("".join(letters) for letters in itertools.product(values, repeat=n))
               for n in (1, 2, 3)}
    order = sorted(widths)
    requests = dict(widths)
    for unseen in range(83):
        if unseen not in chart and unseen not in widths:
            order.append(unseen)
            requests[unseen] = 2
    for glyph in order:
        unit = next(unit for unit in choices[requests[glyph]] if unit not in seen)
        chart[glyph] = unit
        seen.add(unit)
    assert sorted(chart) == list(range(83)) and len(seen) == 83
    return chart


def physical_contexts(chart, targets):
    reverse = {unit: glyph for glyph, unit in chart.items()}
    rendered = []
    for target in targets:
        units = [chart[glyph] for glyph in target["glyphs"]]
        assert [reverse[unit] for unit in units] == target["glyphs"]
        text = "".join(units)
        assert len(text) == target["length"]
        starts = []
        position = 0
        for unit in units:
            starts.append(text[position:position + 8])
            position += len(unit)
        rendered.extend(starts)
    return tuple(rendered)


def chart_keys(row):
    fit = row["train"]["result"]["results"][0]
    keys = [fit["key"]]
    keys.extend(item["result"]["key"] for item in fit["alternatives"] if item["result"]["status"] == "SAT")
    return list(dict.fromkeys(tuple(key) for key in keys))


def examine(edition, packet, row, earlier_cpu):
    began = run.cpu()
    training = packet["windows"][:2]
    targets = packet["windows"][-2:]
    alphabet = prepare.ALPHABET[edition]
    units = open_inventory.inventory("open", [], training)
    assert len(units) == row["train"]["inventory"]
    keys = chart_keys(row)
    samples = []
    for key in keys:
        run.key_witness("variable", units, [], training, key)
        assigned = {g: units[value] for g, value in enumerate(key) if value >= 0}
        for widths in width_witnesses(assigned, targets, alphabet):
            for reverse in (False, True):
                chart = complete_chart(assigned, widths, alphabet, reverse)
                for glyph, name in assigned.items():
                    assert chart[glyph] == name
                contexts = physical_contexts(chart, targets)
                samples.append(dict(chart=[chart[g] for g in range(83)], contexts=contexts))
        if earlier_cpu + run.cpu() - began > 29.5:
            raise TimeoutError("Sparse-crib witness audit exhausted its packet budget")

    evidence = []
    if samples:
        for index in range(40):
            words = [sample["contexts"][index] for sample in samples]
            short = next((i for i, word in enumerate(words) if len(word) < 8), None)
            if short is not None:
                evidence.append(dict(anchor=index, reason="short", witness=[short], value=[words[short]]))
            else:
                different = next((i for i, word in enumerate(words) if word != words[0]), None)
                if different is not None:
                    evidence.append(dict(anchor=index, reason="different", witness=[0, different],
                                         value=[words[0], words[different]]))
    originally_forced = []
    for i, prediction in enumerate(row["predictions"]):
        call = prediction["variable"]
        if call:
            anchor = 20 * i + call["start"]
            assert all(sample["contexts"][anchor] == call["context"] for sample in samples)
            originally_forced.append(anchor)
    seconds = run.cpu() - began
    assert earlier_cpu + seconds < 30
    return dict(case=packet["case"], keys=len(keys), samples=samples, evidence=evidence,
                previously_forced=originally_forced, added_cpu=seconds, total_cpu=earlier_cpu + seconds)


def main():
    report = {}
    archived = {}
    for edition in prepare.ALPHABET:
        path = GENERATED / f"open_{edition}_sealed.json"
        expected = prepare.read(RESULTS / "open_seal.json")["sha256"][path.name]
        assert prepare.sha(path.read_bytes()) == expected
        sealed = prepare.read(path)
        book = prepare.read(GENERATED / f"open_{edition}_input.json")
        old = prepare.read(RESULTS / f"open_{edition}.json")["rows"]
        times = {row["case"]: row["cpu"] for row in old if row["arm"] == "units"}
        all_cases = []
        full = []
        for packet, predicted in zip(book["packets"], sealed["records"]):
            if packet["arm"] != "units":
                continue
            assert packet["case"] == predicted["case"] and predicted["arm"] == "units"
            row = next(item for item in predicted["rows"] if item["dose"] == 2 and item["variant"] == "open")
            proof = examine(edition, packet, row, times[packet["case"]])
            full.append(proof)
            compact = {key: value for key, value in proof.items() if key != "samples"}
            compact["charts"] = len(proof["samples"])
            all_cases.append(compact)
        report[edition] = all_cases
        archived[edition] = full
    prepare.write(GENERATED / "ambiguity_witnesses.json", dict(time=prepare.utc(), editions=archived))
    prepare.write(RESULTS / "ambiguity.json", dict(time=prepare.utc(), editions=report,
                                                   witness_sha=prepare.sha((GENERATED / "ambiguity_witnesses.json").read_bytes())))


if __name__ == "__main__":
    main()
