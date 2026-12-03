"""Extend the folded return screen to the remaining W160 repair arms."""

import json
import resource
from itertools import product
from random import Random
from time import process_time

from audit import ROOT, RECIPES, action_words, build_graph, catalogue, check_arm
from audit import independent_catalogue, w160
from controls import emit, matches, no_doubles


def full_control(framed, patterns, prefix, literal, rng):
    graph = build_graph(framed, patterns, "all", w160.TARGET, prefix, literal=literal)
    words = action_words(framed, graph.labels)
    cards = tuple(range(83))
    for attempt in range(1, 33):
        labels = sorted(set().union(*words))
        operators = {}
        for label in labels:
            order = rng.sample(cards, len(cards))
            while order[0] == 0:
                order = rng.sample(cards, len(cards))
            operators[label] = tuple(order)
        resets = [tuple(rng.sample(cards, len(cards))) for _ in words]
        rows = tuple(emit((0,) + word, operators, deck)[1:]
                     for word, deck in zip(words, resets))
        if set().union(*rows) == set(cards):
            break
    else:
        raise AssertionError("full alphabet absent in all 32 physical draws")
    assert all(map(no_doubles, rows))
    pulls = {label: {destination: source for source, destination in enumerate(order)}
             for label, order in operators.items()}
    for word, deck, row in zip(words, resets, rows):
        for observed, card in enumerate(row, 1):
            site = 0
            for label in reversed(word[:observed]):
                site = pulls[label][site]
            assert card == deck[site]
    folded = matches(words, rows, expected=False)
    return {"draw": attempt, "observed": sum(map(len, rows)), "alphabet": 83,
            "operation_classes": len(labels), "folded_vertices": folded.class_count}


def main():
    # Both prior audit invocations used less than 130 CPU seconds combined.
    # Keep a generous reserve for the last follow-up under the 2,400 s total.
    resource.setrlimit(resource.RLIMIT_CPU, (900, 901))
    start = process_time()
    framed = w160.load_rows()
    bodies = tuple(row[1:] for row in framed)
    january_cuts = []
    literal_arms = []
    controls = []
    rng = Random(17104)
    for key, recipe in RECIPES.items():
        patterns, _ = catalogue(framed, recipe)
        alt, _, _ = independent_catalogue(framed, recipe)
        assert patterns == alt
        for prefix in (False, True):
            control = full_control(framed, patterns, prefix, False, rng)
            controls.append({"catalogue": key, "prefix": prefix, "literal": False, **control})
        if key == "january_50_5":
            for index, prefix in product(range(69, 91), (False, True)):
                arm = check_arm(framed, bodies, patterns, alt, "all", (6, index), prefix)
                january_cuts.append({"unlink": ["E4", index], "prefix": prefix, **arm})
                print("January", index, f"prefix={prefix}", f"conflict={arm['conflict']}",
                      flush=True)
        if key == "constructive_100_2":
            control = full_control(framed, patterns, False, True, rng)
            controls.append({"catalogue": key, "prefix": False, "literal": True, **control})
            for omit in (None, w160.TARGET):
                arm = check_arm(framed, bodies, patterns, alt, "all", omit, False, literal=True)
                literal_arms.append({"unlink": omit is not None, **arm})
                print("literal sections", f"unlink={omit is not None}",
                      f"conflict={arm['conflict']}", flush=True)
    result = {"physical_controls": controls, "january_cuts": january_cuts,
              "literal_section_arms": literal_arms, "cpu_seconds": process_time() - start}
    path = ROOT / "results/work/W171/repairs.json"
    payload = json.dumps(result, separators=(",", ":")) + "\n"
    assert len(payload.encode("utf-8")) < 1024 ** 2
    path.write_text(payload, encoding="utf-8")


if __name__ == "__main__":
    main()
