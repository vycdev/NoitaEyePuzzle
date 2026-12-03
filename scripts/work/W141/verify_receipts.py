"""Re-encode the stored primary witnesses without importing a model helper."""

import hashlib
import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W141"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
RANK = {letter: i for i, letter in enumerate(ALPHABET)}


def read(name):
    return json.loads((RESULTS / name).read_bytes())


def literal_encode(source, carrier, chart, slots):
    text = carrier[:16] + source + carrier[16:]
    assert len(source) == len(carrier) == 32
    labels = dict(zip(slots, chart))
    assert len(chart) == len(slots) and sorted(chart) == list(range(len(slots)))
    ranks = [0, 0, *map(RANK.__getitem__, text)]
    types = [(char, (2 * ranks[i] + ranks[i + 1]) % 3) for i, char in enumerate(text)]
    wire = [labels[item] for item in types]
    assert len(wire) == 64 and all(a != b for a, b in zip(wire, wire[1:]))
    return wire, labels


def assert_compatible(hosts):
    left, right = hosts
    assert left[14:16] != right[14:16] and left[16:] != right[16:]


def partition(values):
    return tuple(tuple(i for i, item in enumerate(values) if item == label)
                 for label in dict.fromkeys(values))


def verify_packet(packet, slots, stats):
    assert_compatible(packet["generating_carriers"])
    args = zip(packet["sources"], packet["generating_carriers"],
               packet["generating_charts"], packet["generating_bodies"], packet["observed"])
    true_charts = []
    for row, carrier, chart, glyphs, exposed in args:
        computed, table = literal_encode(row["text"], carrier, chart, slots)
        assert computed == glyphs and computed[16:48] == exposed
        true_charts.append(table)
        stats["generating_bodies"] += 1
    for setting, choices in packet["answers"].items():
        anchors = packet["bindings"][setting]
        wrong = sum(chart[tuple(item)] != value for chart, leg in zip(true_charts, anchors)
                    for item, value in leg)
        assert wrong == (setting == "swapped_one")
        for text, answer in choices.items():
            assert answer["carrier_pairs"] > 0
            assert_compatible([leg["carrier"] for leg in answer["witness"]])
            for leg, exposed, forced in zip(answer["witness"], packet["observed"], anchors):
                computed, names = literal_encode(text, leg["carrier"], leg["chart"], slots)
                assert computed == leg["glyphs"] and computed[16:48] == exposed
                assert all(names[tuple(item)] == label for item, label in forced)
                stats["surviving_bodies"] += 1


def main():
    for language in ("EN", "FI"):
        old = read(f"{language}_historical.json")
        fresh = read(f"{language}_fresh.json")
        slots = tuple(map(tuple, fresh["chart_inventory"]))
        stats = Counter()
        for path, digest in fresh["inputs"].items():
            data = (ROOT / path).read_bytes()
            assert len(data) == digest["bytes"] and hashlib.sha256(data).hexdigest() == digest["sha256"]
        for row in old["cases"]:
            verify_packet(row, slots, stats)
        enrolled = []
        for row in fresh["roster"]:
            if not row["truth"]:
                continue
            truth = row["truth"]
            copy = row["copy"]
            assert copy["sources"] == [truth, truth]
            assert all(old["text"] != truth["text"] and (old["rune"] != truth["rune"]
                       or abs(old["offset"] - truth["offset"]) >= 32) for old in enrolled)
            enrolled.append(truth)
            verify_packet(copy, slots, stats)
            other = row["control"]
            if other:
                verify_packet(other, slots, stats)
                a, b = other["sources"]
                assert a["text"][2:30] != b["text"][2:30]
                assert a["rune"] != b["rune"] or abs(a["offset"] - b["offset"]) >= 32
                assert a["text"] != truth["text"] and b["text"] != truth["text"]
                shared = {partition(glyphs[2:30]) for packet in (copy, other) for glyphs in packet["observed"]}
                assert len(shared) == 1
                stats["matched_controls"] += 1
        assert stats["surviving_bodies"] == fresh["audit"]["full_body_witnesses"]
        assert len(enrolled) == fresh["copy_summary"]["cases"]
        assert stats["matched_controls"] == fresh["unrelated_summary"]["cases"]
        print(language, dict(stats), flush=True)


if __name__ == "__main__":
    main()
