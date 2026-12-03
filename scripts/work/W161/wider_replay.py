"""Replay the broader edit menus with literal tags and independent finite searches."""

import random
import time
from collections import Counter, defaultdict
from itertools import combinations, product

from design import ARMS, BOUNDARY, RESULTS, TYPES, WORK, load, no_doubles, record, save, utc
from unknown_replay import ENCRYPT, MATERIALIZE, MENU
from wider import MENUS, assess


def chart_ids(alphabet):
    return {(letter, phase): index for index, (letter, phase) in enumerate(
        (letter, phase) for letter in alphabet for phase in range(3))}


def class_of(edits):
    if not edits:
        return "none"
    if len(edits) == 1:
        return edits[0][1]
    return "two_edits" if len(edits) == 2 else f"{len(edits)}_edits"


def brute(text, alphabet, b, c, sites, depth, center):
    ids = chart_ids(alphabet)
    type_c = ENCRYPT(text, ids)
    chart_c = set(zip(type_c, c))
    choices = [
        [(site, "deletion", None)]
        + [(site, "insertion", char) for char in alphabet]
        + [(site, "substitution", char) for char in alphabet if char != text[center + site]]
        for site in range(sites)
    ]
    found = {}
    evaluated = legal = 0
    for edit_count in range(depth + 1):
        for active in combinations(choices, edit_count):
            for trace in product(*active):
                evaluated += 1
                source = MATERIALIZE(text, trace, center)
                type_b = ENCRYPT(source, ids)
                if len(type_b) < len(b) or not no_doubles(type_b):
                    continue
                lookup = set(zip(type_b, b)) | chart_c
                if len(lookup) == len({x for x, _ in lookup}) == len({y for _, y in lookup}):
                    found.setdefault(source, class_of(trace))
                    legal += 1
    return evaluated, legal, found


def matches(brute_result, score):
    raw, compatible, found = brute_result
    assert raw == score["raw"] and compatible == score["compatible_scripts"]
    assert found == {variant: label for label, variant, _ in score["survivors"]}
    assert not score["unresolved"]


def tiny_brute():
    rng = random.Random(1610802)
    alphabet, size, center = "AB", 16, 4
    ids = chart_ids(alphabet)
    checks = Counter()
    for i in range(30):
        kind = ARMS[i % len(ARMS)]
        while True:
            text = "".join(rng.choices(alphabet, k=size))
            c = ENCRYPT(text, ids)
            options = [variant for variant, k in MENU(text, alphabet, center, range(4)).items()
                       if k == kind and no_doubles(ENCRYPT(variant, ids))]
            if no_doubles(c) and options:
                break
        b = ENCRYPT(rng.choice(options), ids)[:12]
        for sites, depth in MENUS:
            scored = assess(text, alphabet, b, c, sites, depth, center)
            direct = brute(text, alphabet, b, c, sites, depth, center)
            matches(direct, scored)
            checks["script_checks"] += direct[0]
            checks["menu_checks"] += 1
    return checks


def replay(packet, result):
    text, alphabet = packet["intact"], packet["alphabet"]
    _, b, c = packet["observed"]
    ids = chart_ids(alphabet)
    tags_c = ENCRYPT(text, ids)
    for label, variant, trace in result["survivors"]:
        assert MATERIALIZE(text, trace) == variant and class_of(trace) == label
        tags_b = ENCRYPT(variant, ids)
        assert no_doubles(tags_b) and len(tags_b) >= len(b)
        requirements = set(zip(tags_b, b)) | set(zip(tags_c, c))
        existing = dict(requirements)
        used = set(existing.values())
        assert len(requirements) == len(existing) == len(used)
        full = existing | dict(zip(sorted(set(ids.values()) - set(existing)),
                                   sorted(set(ids.values()) - used)))
        chart = {kind: full[ident] for kind, ident in ids.items()}
        assert ENCRYPT(variant, chart)[:len(b)] == b and ENCRYPT(text, chart) == c
    for reason, (prefix, pair) in result["examples"].items():
        kinds = {"B": ENCRYPT(prefix, ids), "C": tags_c}
        (side, i), (other, j) = pair
        equality = kinds[side][i] == kinds[other][j]
        if reason == "double":
            assert side == other == "B" and i + 1 == j and equality
        else:
            glyphs = {"B": b, "C": c}
            assert equality != (glyphs[side][i] == glyphs[other][j])


def main():
    utc_begin, clock = utc(), time.perf_counter()
    seal = load(RESULTS / "wider_seal.json")
    assert seal["answers"] == record(WORK / "wider_calls.json")
    assert seal["packets"] == record(WORK / "packets.json")
    assert load(RESULTS / "seal.json")["predictions"] == record(WORK / "calls.json")
    assert load(RESULTS / "inputs.json")["edit_manifest"] == record(WORK / "edits.json")
    packets, truth, known, all_calls = (load(WORK / f"{n}.json") for n in
                                       ("packets", "edits", "calls", "wider_calls"))
    row_grades = load(RESULTS / "grades.json")
    tallies = defaultdict(Counter)
    examples = {}
    direct_audit = {}
    detailed = {}
    for ident, packet in packets.items():
        answer = truth[ident]
        arm = answer["arm"]
        rows = all_calls[ident]
        assert {tuple(row[:2]) for row in rows["4:2"]["survivors"]} == {
            tuple(row) for row in known[ident]["calls"]["C24"]["survivors"]}
        direct_key = f"{answer['language']} {arm}"
        if direct_key not in direct_audit:
            _, b, c = packet["observed"]
            checked = brute(packet["intact"], packet["alphabet"], b, c, 8, 2, BOUNDARY)
            matches(checked, rows["8:2"])
            direct_audit[direct_key] = {"packet": ident, "scripts": checked[0], "compatible_scripts": checked[1]}
        detailed[ident] = {"arm": arm, "menus": {}}
        true_text = MATERIALIZE(packet["intact"], answer["edits"])
        for label, examined in rows.items():
            replay(packet, examined)
            assert examined["raw"] == (sum(examined["rejected"].values())
                                       + examined["compatible_scripts"] + examined["unresolved"])
            if not examined["unresolved"]:
                assert [source for _, source, _ in examined["survivors"]].count(true_text) == 1
            call = examined["call"]
            counts = tallies[label, arm]
            counts["cases"] += 1
            counts["correct"] += call == arm
            counts["false_one_edit"] += call in TYPES and call != arm
            counts["capped"] += bool(examined["unresolved"])
            counts["replays"] += len(examined["survivors"])
            counts["visited_branches"] += examined["branches"]
            counts["raw_scripts"] += examined["raw"]
            counts["truth_class_changed"] += any(kind != arm and text == true_text
                                                 for kind, text, _ in examined["survivors"])
            if rows["4:2"]["call"] == arm and call is None and (label, arm) not in examples:
                rival = next((row for row in examined["survivors"] if row[0] != arm), None)
                if rival is not None:
                    examples[label, arm] = {"packet": ident, "rival": rival}
            detailed[ident]["menus"][label] = {"call": call, "counts": examined["counts"],
                                               "unresolved": examined["unresolved"],
                                               "visited_branches": examined["branches"]}
    performance = {}
    frozen_ab = sum(row_grades["tally"]["AB"][kind]["correct"] for kind in TYPES)
    for menu in next(iter(all_calls.values())):
        arms = {arm: tallies[menu, arm] for arm in ARMS}
        gain = sum(arms[arm]["correct"] for arm in TYPES) - frozen_ab
        passed = gain >= 8 and all(arms[kind]["correct"] >= 24 for kind in TYPES)
        passed &= all(arms[kind]["false_one_edit"] <= 2 for kind in ARMS[3:])
        performance[menu] = {"arms": arms, "retains_frozen_thresholds": passed,
                             "gain_relative_to_frozen_AB": gain}
    out = {"tallies": performance, "direct_full_size": direct_audit,
           "tiny_oracle": tiny_brute(), "cases": detailed,
           "examples": {" ".join(tags): row for tags, row in examples.items()},
           "start_utc": utc_begin, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "wider_grades.json", out)
    print({"tallies": performance, "tiny_oracle": out["tiny_oracle"], "seconds": out["seconds"]})


if __name__ == "__main__":
    main()
