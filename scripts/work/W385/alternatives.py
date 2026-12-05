"""Literal constraints when adjacent copies of one letter can emit different glyphs."""

import argparse
from collections import Counter, defaultdict
from itertools import permutations, product
from random import Random
from time import perf_counter

import screen

CONTROL_SEED = 3853852
ORDER = screen.framing.ORDER
H, C = screen.SOURCE
STEM_LEN = len(screen.STEM)
MENU_GROUPS = ("original_aligned", "original_crossed", "added")


def all_sites():
    fixed = set(screen.make_sites(crossed=True))
    rows = []
    for panels, offsets in zip(screen.TRIPLES, screen.OFFSETS):
        fork = offsets[-1]
        for p, q in permutations(panels, 2):
            for h, c in product(range(fork + 1), repeat=2):
                site = ((p, h), (q, c))
                group = MENU_GROUPS[2]
                if site in fixed:
                    group = MENU_GROUPS[int(h != c)]
                rows.append((site, fork, group))
    assert len(rows) == 6396
    return rows


def overlapping(site):
    (_, h), (_, c) = site
    return range(max(h, c), min(h + len(H), c + len(C)))


def geometry(site, fork):
    (_, h), (_, c) = site
    overlap = overlapping(site)
    earlier = tuple(t for t in overlap if t < fork and H[t - h] != C[t - c])
    same_at_fork = fork in overlap and H[fork - h] == C[fork - c]
    return earlier, same_at_fork


def rounded_tail(score, null_scores):
    return (1 + sum(value >= score for value in null_scores)) / (1 + len(null_scores))


def stationary_plan(bodies, site):
    (p, h), (q, c) = site
    left = bodies[p][h:h + len(H)]
    right = bodies[q][c:c + len(C)]
    if len(left) != len(H) or len(right) != len(C):
        raise ValueError(f"short source span at {site}")
    meanings = {}
    for index, (glyph, letter) in enumerate(zip(left[:STEM_LEN] + right[:STEM_LEN], screen.STEM * 2)):
        if meanings.setdefault(glyph, letter) != letter:
            stage = "hunting_stem" if index < STEM_LEN else "cultivating_stem"
            return stage, (), (), ()
        if index + 1 == STEM_LEN:
            frozen = frozenset(meanings)
    tails = (left[STEM_LEN:], right[STEM_LEN:])
    supports = tuple(sum(glyph in frozen for glyph in tail) for tail in tails)
    constants, equality = [], []
    seen = {}
    for index, glyph in enumerate(tails[0] + tails[1]):
        if glyph in meanings:
            constants.append((index, meanings[glyph]))
        elif glyph in seen:
            equality.append((seen[glyph], index))
        else:
            seen[glyph] = index
    return "suffix", supports, constants, equality


def verify_tail(tail, constants, equality):
    return all(tail[i] == a for i, a in constants) and all(tail[i] == tail[j] for i, j in equality)


def stationary(bodies, menu, tails):
    by_group = {group: Counter() for group in MENU_GROUPS}
    possible = []
    exacts = []
    for site, _, group in menu:
        stage, supports, constants, equality = stationary_plan(bodies, site)
        by_group[group][stage] += 1
        if stage != "suffix":
            continue
        enough = min(supports) >= screen.MIN_FORECASTS
        if verify_tail(tails[0], constants, equality):
            by_group[group]["exact"] += 1
            by_group[group]["qualifying"] += enough
            exacts.append((site, supports))
        if enough:
            by_group[group]["enough_support"] += 1
            possible.append((constants, equality))
    scores = [sum(verify_tail(tail, constants, equality) for constants, equality in possible) for tail in tails]
    assert scores[0] == sum(group["qualifying"] for group in by_group.values())
    return {"counts": by_group, "exact_sites": exacts, "score": scores[0],
            "null_histogram": sorted(Counter(scores[1:]).items()), "null_scores": scores[1:],
            "p": rounded_tail(scores[0], scores[1:])}


def clock_mismatches(bodies, site):
    (p, h), (q, c) = site
    left, right = bodies[p], bodies[q]
    counts = [0, 0, 0, 0]
    first = None
    for t in overlapping(site):
        a, b = H[t - h], C[t - c]
        g, k = left[t], right[t]
        if (a == b) == (g == k):
            continue
        zone = int(t - h >= STEM_LEN or t - c >= STEM_LEN)
        direction = int(a != b)
        counts[2 * zone + direction] += 1
        if first is None:
            first = (t, a, b, g, k)
    return counts, first


def clocked(bodies, menu):
    by_group = {group: Counter() for group in MENU_GROUPS}
    conflicts = []
    for site, fork, group in menu:
        earlier, fork_equal = geometry(site, fork)
        bins, first = clock_mismatches(bodies, site)
        counts = by_group[group]
        counts["settings"] += 1
        counts["prefix_impossible"] += bool(earlier)
        counts["same_letter_at_fork"] += fork_equal
        counts["geometry_compatible"] += not earlier and not fork_equal
        counts["exact"] += first is None
        conflicts.append([bins, first])
    return {"counts": by_group, "conflicts": conflicts,
            "bin_order": ("stem split", "stem collision", "suffix split", "suffix collision")}


def trie_schedule():
    forks = [
        (0, (ORDER,)),
        (2, (screen.TRIPLES[0], ("W2", "E3", "W3", *screen.TRIPLES[1]))),
        (5, (screen.TRIPLES[0], ("W2",), ("W3",), ("E3", *screen.TRIPLES[1]))),
        (9, (screen.TRIPLES[0], ("W2",), ("W3",), ("E3",), screen.TRIPLES[1])),
        (20, (screen.TRIPLES[0], ("W2",), ("W3",), ("E3",), ("E4",), ("W4",), ("E5",))),
        (24, tuple((panel,) for panel in ORDER)),
    ]
    lengths = dict(zip(ORDER, screen.LENGTHS))
    previous = {panel: ORDER for panel in ORDER}
    groups = (ORDER,)
    schedule = []
    split = dict(forks)
    for pos in range(max(lengths.values())):
        groups = split.get(pos, groups)
        active = [tuple(panel for panel in group if pos < lengths[panel]) for group in groups]
        schedule.append([(group, previous[group[0]]) for group in active if group])
        previous = {panel: group for group in active for panel in group}
    return schedule


def plant_carrier(terrain, assigned, bank):
    bodies = {panel: [] for panel in ORDER}
    for t, nodes in enumerate(terrain):
        siblings = defaultdict(set)
        forced = []
        for (members, parent), ranks in nodes:
            letters = {assigned[p, t] for p in members if (p, t) in assigned}
            assert len(letters) <= 1
            forced.append((next(iter(letters), None), members, parent, ranks))
        for letter, members, parent, ranks in sorted(forced, key=lambda group: group[0] is None):
            blocked = siblings[parent]
            if t == 0:
                glyph = 66
                assert letter is None or glyph in bank[letter]
            else:
                previous = bodies[members[0]][-1]
                candidates = ranks if letter is None else bank[letter]
                glyph = next(rank for rank in candidates if rank not in blocked and rank != previous)
            for panel in members:
                bodies[panel].append(glyph)
            blocked.add(glyph)
    return {panel: tuple(body) for panel, body in bodies.items()}


def carrier_pair(site, key_seed, filler_seed):
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    ranks = Random(key_seed).sample([v for v in range(83) if v != 66], 77)
    bank = {"I": (66, ranks.pop(), ranks.pop())}
    for letter in alphabet.replace("I", ""):
        bank[letter] = tuple(ranks.pop() for _ in range(3))
    assert not ranks and len({val for pool in bank.values() for val in pool}) == 78
    filler = Random(filler_seed)
    terrain = [[(node, filler.sample(range(83), 83)) for node in group] for group in trie_schedule()]
    assigned = {(panel, start + rel): a for (panel, start), text in zip(site, screen.SOURCE)
                for rel, a in enumerate(text)}
    positive = plant_carrier(terrain, assigned, bank)
    background = plant_carrier(terrain, {}, bank)
    for packet in (positive, background):
        screen.validate_bodies(packet)
        for body in packet.values():
            assert body[0] == 66 and all(a != b for a, b in zip(body, body[1:]))
    reverse = {value: letter for letter, pool in bank.items() for value in pool}
    assert all(reverse[positive[p][t]] == a for (p, t), a in assigned.items())
    return positive, background


def controls(menu, tails):
    rng = Random(CONTROL_SEED)
    feasible = defaultdict(list)
    for site, fork, group in menu:
        if not geometry(site, fork)[0]:
            feasible[group].append(site)
    tickets = []
    for group in MENU_GROUPS:
        for site in rng.sample(feasible[group], 8):
            seeds = [rng.getrandbits(64), rng.getrandbits(64)]
            packets = carrier_pair(site, *seeds)
            grades = [stationary(packet, menu, tails) for packet in packets]
            for grade in grades:
                grade.pop("null_scores")
            supports = dict(grades[0]["exact_sites"])[site]
            tickets.append({"group": group, "site": site, "seeds": seeds, "support": supports,
                            "positive": grades[0], "background": grades[1]})
    passed = sum(min(t["support"]) >= screen.MIN_FORECASTS and t["positive"]["p"] <= .01 for t in tickets)
    false = sum(t["background"]["score"] > 0 and t["background"]["p"] <= .01 for t in tickets)
    return {"controller_seed": CONTROL_SEED, "feasible_sites": {g: len(v) for g, v in feasible.items()},
            "positives_passed": passed, "background_flags": false, "tickets": tickets}


def null_tails():
    return [h[STEM_LEN:] + c[STEM_LEN:] for h, c in [screen.SOURCE] + list(screen.generate_nulls())]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes"))
    stage = parser.parse_args().stage
    start = perf_counter()
    menu = all_sites()
    tails = null_tails()
    if stage == "controls":
        output = controls(menu, tails)
    else:
        hashes = {}
        screen.validate_documents(hashes)
        bodies = screen.framing.eye_bodies(hashes)
        screen.validate_bodies(bodies)
        output = {"inputs": hashes, "stationary": stationary(bodies, menu, tails),
                  "clocked": clocked(bodies, menu)}
    output["seconds"] = perf_counter() - start
    screen.write(f"alternatives_{stage}.json", output, compact=stage == "eyes")
    print(stage, output["seconds"])


if __name__ == "__main__":
    main()
