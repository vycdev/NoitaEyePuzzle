"""Test pair inequality on fully captured alphanumeric Morse symbols."""

import json
import random
from collections import Counter
from time import perf_counter

import decimal_morse as alphabet_trial
import oriented
import relations
import replay
import replay_decimal
import screen


def phases(text):
    return [phase for phase in (0, 1)
            if len(text) >= phase + 2 and
            all(a != b for a, b in zip(text[phase::2], text[phase + 1::2]))]


def inner(wire):
    words = wire.split("/")[1:-1]
    return "".join(alphabet_trial.DECODE[word] for word in words)


def independent_inner(wire):
    a, b = wire.index("/"), wire.rindex("/")
    return "" if a == b else "".join(replay_decimal.token(t) for t in wire[a + 1:b].split("/"))


def independent_phases(text):
    passed = []
    for phase in (0, 1):
        starts = list(range(phase, len(text) - 1, 2))
        if starts and all(len(set(text[i:i + 2])) == 2 for i in starts):
            passed.append(phase)
    return passed


def qualify():
    good_text = "ET0123456789"
    bad_text = "ET0111456789"
    good, bad = ("".join(alphabet_trial.ENCODE[c] + "/" for c in text)[1:-1]
                 for text in (good_text, bad_text))
    assert alphabet_trial.factor(good) and alphabet_trial.factor(bad)
    assert phases(inner(good)) == independent_phases(independent_inner(good)) == [0, 1]
    assert phases(inner(bad)) == independent_phases(independent_inner(bad)) == []


def compare(packet, flags, replayed, orientations, settings, capture=False):
    candidates = []
    found = Counter()
    compatible = []
    for setting in settings:
        up, down = divmod(setting, relations.SIZE)
        primary = [inner(relations.project(body, faces, up, down)) for body, faces in zip(packet, flags)]
        equivalent = [independent_inner(replay_decimal.project(body, faces, up, down))
                      for body, faces in zip(replayed, orientations)]
        assert equivalent == primary
        results = [phases(text) for text in primary]
        assert results == [independent_phases(text) for text in equivalent]
        for panel, phase in enumerate(results):
            if phase:
                found[panel] += 1
        if all(results):
            compatible.append(setting)
        if capture:
            candidates.append({"setting": setting, "fully_captured_symbols": primary, "good_pair_phases": results})
    return {"compatible_settings": compatible, "by_body": dict(found), "candidates": candidates}


def main():
    before = perf_counter()
    qualify()
    data, flags = screen.eye_input()
    physical, orientations = replay.physical_bodies()
    receipt = json.loads((screen.RESULTS / "decimal.json").read_text(encoding="utf-8"))
    results = {}
    controls = list(screen.shuffles(data, oriented.ORIENTED_NULL_SEED, screen.NULL_COUNT, flags))
    for mode in ("split", "relation"):
        entry = receipt[mode]
        observed = compare(data, flags, physical, orientations, entry["target"]["survivors"]["factor"], True)
        comparison = []
        rng = random.Random(oriented.ORIENTED_NULL_SEED)
        for (packet, draws), row in zip(controls, entry["nulls"]):
            replayed = [replay.repeat_null(body, rng, side, draw)
                        for body, side, draw in zip(physical, orientations, draws)]
            assert row["sha"] == replay.digest(replayed)
            comparison.append(compare(packet, flags, replayed, orientations, row["scan"]["survivors"]["factor"]))
        count = len(observed["compatible_settings"])
        tail = [1 + sum(len(row["compatible_settings"]) >= count for row in comparison), 1 + len(comparison)]
        results[mode] = {"target": observed, "nulls": comparison, "tail": tail}
    results["seconds"] = perf_counter() - before
    screen.dump(screen.RESULTS / "decimal_pairs.json", results)
    print(json.dumps({mode: {"compatible": results[mode]["target"]["compatible_settings"],
                            "by_body": results[mode]["target"]["by_body"], "tail": results[mode]["tail"]}
                      for mode in ("split", "relation")}))


if __name__ == "__main__":
    main()
