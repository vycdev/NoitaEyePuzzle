"""Independent grouped and absolute-coordinate checks for W385's alternatives."""

import argparse
from collections import Counter, defaultdict
from itertools import permutations, product
import json
from random import Random
from time import perf_counter

import alternatives
import replay


def pair_forks(bodies):
    actual = {}
    for p, q in permutations(replay.PANELS, 2):
        actual[(p, q)] = sum(1 for _ in replay.prefix_pairs((bodies[p], bodies[q])))
    return actual


def audit_corpus_packet(bodies, reference):
    assert tuple(map(len, bodies.values())) == (98, 102, 117, 101, 136, 123, 118, 119, 113)
    assert all(body[0] == 66 and all(a != b for a, b in zip(body, body[1:])) for body in bodies.values())
    assert pair_forks(bodies) == reference


def absolute_cells(texts, site, bodies):
    return [{i: (a, bodies[p][i]) for i, a in enumerate(text, start)}
            for text, (p, start) in zip(texts, site)]


def check_clock(texts, stem, site, bodies):
    left, right = absolute_cells(texts, site, bodies)
    pairs = [(t, left[t], right[t]) for t in sorted(left.keys() & right.keys())]
    by_kind = [0] * 4
    rejects = []
    for t, (a, g), (b, h) in pairs:
        collisions = (len({a, b}), len({g, h}))
        if collisions == (1, 2) or collisions == (2, 1):
            both_stems = all(t - start < stem for _, start in site)
            bin_index = 2 * (not both_stems) + (collisions == (2, 1))
            by_kind[bin_index] += 1
            rejects.append([t, a, b, g, h])
    return [by_kind, next(iter(rejects), None)]


def shuffled_forms(texts, stem):
    rng = Random(3852253)
    output = [texts]
    for _ in range(999):
        pair = []
        for text in texts:
            letters = list(text[stem:])
            rng.shuffle(letters)
            pair.append(text[:stem] + "".join(letters))
        output.append(tuple(pair))
    return output


def packet_audit(bodies, menu, texts, stem, forms, saved):
    counters = {group: Counter() for group in alternatives.MENU_GROUPS}
    score_rules = []
    exacts = []
    for site, _, group in menu:
        left, right = absolute_cells(texts, site, bodies)
        sections = [list(placed.values()) for placed in (left, right)]
        left_seen, all_seen = defaultdict(set), defaultdict(set)
        for letter, glyph in sections[0][:stem]:
            left_seen[glyph].add(letter)
        if any(len(letters) > 1 for letters in left_seen.values()):
            counters[group]["hunting_stem"] += 1
            continue
        for letters in (sections[0][:stem], sections[1][:stem]):
            for letter, glyph in letters:
                all_seen[glyph].add(letter)
        if any(len(letters) > 1 for letters in all_seen.values()):
            counters[group]["cultivating_stem"] += 1
            continue
        counters[group]["suffix"] += 1
        supports = tuple(sum(g in left_seen for _, g in section[stem:]) for section in sections)
        indices = defaultdict(list)
        for branch, section in enumerate(sections):
            for offset, (letter, glyph) in enumerate(section):
                indices[glyph].append((branch, offset))
                all_seen[glyph].add(letter)
        enough = min(supports) >= 8
        if enough:
            counters[group]["enough_support"] += 1
            score_rules.append([tuple(group) for group in indices.values() if len(group) > 1])
        if all(len(letters) == 1 for letters in all_seen.values()):
            counters[group]["exact"] += 1
            counters[group]["qualifying"] += enough
            exacts.append([[list(leg) for leg in site], list(supports)])
    assert counters == saved["counts"] and exacts == saved["exact_sites"]

    def consistent(rule, form):
        return all(len({form[b][i] for b, i in group}) == 1 for group in rule)

    scores = [sum(consistent(rule, form) for rule in score_rules) for form in forms]
    assert scores[0] == saved["score"]
    assert [list(pair) for pair in sorted(Counter(scores[1:]).items())] == saved["null_histogram"]
    if "null_scores" in saved:
        assert scores[1:] == saved["null_scores"]
    assert saved["p"] == (1 + sum(value >= scores[0] for value in scores[1:])) / 1000


def small_clock_truth():
    maps = tuple(dict(zip("AB", ranks)) for ranks in permutations(range(3), 2))
    texts = tuple("".join(pair) for pair in product("AB", repeat=2))
    audited = 0
    examples = Counter()
    for starts, known in product(((0, 0), (0, 1), (1, 0)), product(texts, repeat=2)):
        site = (("H", starts[0]), ("C", starts[1]))
        cases = set()
        for schedule in product(maps, repeat=max(starts) + 2):
            cases.add(tuple(schedule[start + i][letter] for start, text in zip(starts, known)
                            for i, letter in enumerate(text)))
        for glyphs in product(range(3), repeat=4):
            body = {branch: [None] * start + list(glyphs[2 * i:2 * i + 2])
                    for i, (branch, start) in enumerate(site)}
            counts, _ = check_clock(known, 1, site, body)
            assert (sum(counts) == 0) == (glyphs in cases)
            for category, count in zip(("stem_split", "stem_collision", "suffix_split", "suffix_collision"), counts):
                examples[category] += bool(count)
            audited += 1
    assert all(examples.values())
    return audited, examples


def small_stationary_truth():
    chart_set = tuple(dict(zip(range(3), ranks)) for ranks in product("AB", repeat=3))
    count = 0
    for letters in product("AB", repeat=4):
        for glyphs in product(range(3), repeat=4):
            buckets = defaultdict(set)
            for letter, glyph in zip(letters, glyphs):
                buckets[glyph].add(letter)
            assert all(len(letters) <= 1 for letters in buckets.values()) == any(
                all(chart[g] == a for g, a in zip(glyphs, letters)) for chart in chart_set)
            count += 1
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes"))
    stage = parser.parse_args().stage
    start = perf_counter()
    menu = alternatives.all_sites()
    _, texts, stem = replay.sources()
    forms = shuffled_forms(texts, stem)
    saved = replay.load(f"alternatives_{stage}.json")
    bodies = replay.physical_csv()
    if stage == "controls":
        forks = pair_forks(bodies)
        for ticket in saved["tickets"]:
            site = tuple(tuple(leg) for leg in ticket["site"])
            positive, background = alternatives.carrier_pair(site, *ticket["seeds"])
            for packet, kind in ((positive, "positive"), (background, "background")):
                audit_corpus_packet(packet, forks)
                packet_audit(packet, menu, texts, stem, forms, ticket[kind])
        packets, clocked = 48, 0
        tiny_clock, examples = small_clock_truth()
        tiny_homophony = small_stationary_truth()
        extra = {"tiny_clock_cases": tiny_clock, "tiny_clock_conflict_coverage": examples,
                 "tiny_stationary_cases": tiny_homophony}
    else:
        packet_audit(bodies, menu, texts, stem, forms, saved["stationary"])
        group_counts = {group: Counter() for group in alternatives.MENU_GROUPS}
        for (site, fork, group), record in zip(menu, saved["clocked"]["conflicts"]):
            assert check_clock(texts, stem, site, bodies) == record
            p, q = (start for _, start in site)
            alignment = [(t, texts[0][t - p], texts[1][t - q])
                         for t in range(max(p, q), min(p + len(texts[0]), q + len(texts[1])))]
            bad = any(t < fork and a != b for t, a, b in alignment)
            same_fork = any(t == fork and a == b for t, a, b in alignment)
            group_counts[group].update(settings=1, prefix_impossible=bad, same_letter_at_fork=same_fork,
                                       geometry_compatible=not bad and not same_fork, exact=record[1] is None)
        assert group_counts == saved["clocked"]["counts"]
        packets, clocked, extra = 1, len(menu), {}
    receipt = {"stationary_packets": packets, "stationary_placements": packets * len(menu),
               "stationary_null_scores": packets * 999, "clocked_placements": clocked,
               "seconds": perf_counter() - start, **extra}
    (replay.OUT / f"replay_alternatives_{stage}.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(stage, receipt["seconds"])


if __name__ == "__main__":
    main()
