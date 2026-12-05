"""Necessary orbit constraints for W388 under any fixed advancing permutation."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations
import json
from math import gcd, lcm
from random import Random
from time import perf_counter

from advances import LAYOUTS, Span, menu, observed, verify_menu
from replay import load_physical, pattern, reconstitute
from run import revalue
from screen import GLYPHS, MAXIM, PANEL_NAMES, RESULTS, branch_labels, freeze_digest, load_csv


SEED = 2026120538804
PARTITIONS = ((83,), (41, 42), (1, 2, 3, 7, 11, 13, 17, 29))


def points(trial, panel, side=0):
    return tuple((glyph, letter, t, side)
                 for span, glyphs in zip((trial.title, trial.maxim), observed(trial, panel))
                 for letter, glyph, t in zip(span.text, glyphs, span.clocks()))


def weighted_components(rows):
    graph = defaultdict(list)
    for glyph, letter, clock, side in rows:
        a, b = (0, glyph), (1, letter)
        graph[a].append((b, clock, side))
        graph[b].append((a, -clock, -side))
    remaining = set(graph)
    while remaining:
        start = min(remaining)
        potential, queue, deltas = {start: (0, 0)}, [start], set()
        for here in queue:
            t, phase = potential[here]
            for there, dt, dp in graph[here]:
                proposal = t + dt, phase + dp
                if there not in potential:
                    potential[there] = proposal
                    queue.append(there)
                else:
                    u, q = potential[there]
                    deltas.add((proposal[0] - u, proposal[1] - q))
        remaining.difference_update(potential)
        glyphs = tuple(sorted(value for kind, value in potential if kind == 0))
        names = tuple(sorted(value for kind, value in potential if kind == 1))
        yield glyphs, names, potential, deltas


def residue_domains(rows, size, free_phase):
    domains = {}
    for glyphs, names, potential, deltas in weighted_components(rows):
        raw = [potential[(0, glyph)] for glyph in glyphs]
        chart = [potential[(1, letter)] for letter in names]
        domains[glyphs] = {
            (p, phase)
            for p in range(max(len(raw), len(chart)), size + 1)
            for phase in (range(p) if free_phase else (0,))
            if all((t + phase * q) % p == 0 for t, q in deltas)
            and len({(t + phase * q) % p for t, q in raw}) == len(raw)
            and len({(t + phase * q) % p for t, q in chart}) == len(chart)
        }
    return domains


def local_elimination(rows, size):
    # Link previous emissions of each named letter, with no named nodes in the graph.
    neighbors = defaultdict(list)
    previous = {}
    for glyph, letter, clock, side in rows:
        assert side == 0
        neighbors[glyph]
        if letter in previous:
            older, time = previous[letter]
            neighbors[older].append((glyph, time - clock))
            neighbors[glyph].append((older, clock - time))
        previous[letter] = glyph, clock

    unseen, output = set(neighbors), {}
    while unseen:
        start = min(unseen)
        positions, stack, discrepancy = {start: 0}, [start], 0
        while stack:
            a = stack.pop()
            for b, shift in neighbors[a]:
                value = positions[a] + shift
                if b in positions:
                    discrepancy = gcd(discrepancy, value - positions[b])
                else:
                    positions[b] = value
                    stack.append(b)
        chart = {letter: positions[glyph] + clock for letter, (glyph, clock) in previous.items()
                 if glyph in positions}
        output[tuple(sorted(positions))] = {
            (p, 0)
            for p in range(max(len(positions), len(chart)), size + 1)
            if discrepancy % p == 0
            and len({value % p for value in positions.values()}) == len(positions)
            and len({value % p for value in chart.values()}) == len(chart)
        }
        unseen.difference_update(positions)
    return output


def direct_pair_replay(rows, size):
    # Standard alternating paths populate raw and named coordinates at each tested modulus.
    raw_edges, name_edges = defaultdict(list), defaultdict(list)
    for glyph, letter, clock, side in rows:
        raw_edges[glyph].append((letter, clock, side))
        name_edges[letter].append((glyph, clock, side))
    remaining = set(raw_edges)
    components = {}
    while remaining:
        start = min(remaining)
        raw, names, pending = {start}, set(), [start]
        for glyph in pending:
            for letter, _, _ in raw_edges[glyph]:
                if letter in names:
                    continue
                names.add(letter)
                for other, _, _ in name_edges[letter]:
                    if other not in raw:
                        raw.add(other)
                        pending.append(other)
        remaining.difference_update(raw)
        components[tuple(sorted(raw))] = {
            (p, q)
            for p in range(max(len(raw), len(names)), size + 1)
            for q in range(p)
            if direct_residue(raw_edges, name_edges, start, p, q)
        }
    return components


def direct_residue(raw_edges, name_edges, start, period, phase):
    glyphs, names = {start: 0}, {}
    pending = [start]
    for glyph in pending:
        for letter, clock, side in raw_edges[glyph]:
            letter_cell = (glyphs[glyph] + clock + side * phase) % period
            if letter in names:
                if names[letter] != letter_cell:
                    return False
                continue
            if letter_cell in names.values():
                return False
            names[letter] = letter_cell
            for other, t, i in name_edges[letter]:
                cell = (letter_cell - t - i * phase) % period
                if other in glyphs:
                    if glyphs[other] != cell:
                        return False
                else:
                    if cell in glyphs.values():
                        return False
                    glyphs[other] = cell
                    pending.append(other)
    return True


def local_domains(rows, size):
    domains = residue_domains(rows, size, False)
    assert domains == local_elimination(rows, size)
    return domains


def same_shape(left, right):
    expected = pattern(left) == pattern(right)
    forward, reverse = {}, {}
    for a, b in zip(left, right):
        if forward.setdefault(a, b) != b or reverse.setdefault(b, a) != a:
            assert not expected
            return False
    assert expected
    return True


def permutation(partition, rng):
    deck = rng.sample(range(sum(partition)), sum(partition))
    successors = [None] * len(deck)
    start = 0
    for p in partition:
        group = deck[start:start + p]
        for a, b in zip(group, group[1:] + group[:1]):
            successors[a] = b
        start += p
    return tuple(successors)


def orbit(forward, starting):
    cycle = [starting]
    glyph = forward[starting]
    while glyph != starting:
        cycle.append(glyph)
        glyph = forward[glyph]
    return cycle


def clock_emission(forward, chart_glyph, clock):
    cycle = orbit(forward, chart_glyph)
    return cycle[(-clock) % len(cycle)]


def replay_location(forward, glyph, clock):
    for _ in range(clock):
        glyph = forward[glyph]
    return glyph


def control_panels(panels, coordinates, shapes, trials):
    rng = Random(SEED)
    controls = []
    for layout in LAYOUTS:
        group = [trial for trial in trials if trial.layout == layout]
        for i, partition in enumerate(PARTITIONS):
            for j, q in enumerate((0, rng.randrange(1, lcm(*partition)))):
                a = group[(17 * i + j) % len(group)]
                b = next(trial for trial in reversed(group) if trial.panel != a.panel)
                forward = permutation(partition, rng)
                words = a.title.text + a.maxim.text
                alphabet = sorted(set(words))
                chart = dict(zip(alphabet, rng.sample(GLYPHS, len(alphabet))))
                samples = {}
                for side, trial in enumerate((a, b)):
                    panel = panels[trial.panel]
                    glyphs = [panel[0].glyph, 66] + rng.choices(GLYPHS, k=len(panel) - 2)
                    for span in (trial.title, trial.maxim):
                        for t, letter in zip(span.clocks(), span.text):
                            glyphs[t + 1] = clock_emission(forward, chart[letter], t + side * q)
                    packet = tuple(revalue(cell, glyph) for cell, glyph in zip(panel, glyphs))
                    rebuilt = reconstitute(packet, coordinates[trial.panel], shapes[trial.panel])
                    for glyph, letter, t, _ in points(trial, rebuilt):
                        period = len(orbit(forward, glyph))
                        assert replay_location(forward, glyph, (t + side * q) % period) == chart[letter]
                    samples[side] = rebuilt
                assert all(same_shape(l, r) for l, r in zip(observed(a, samples[0]), observed(b, samples[1])))
                rows = points(a, samples[0]) + points(b, samples[1], 1)
                domains = residue_domains(rows, len(GLYPHS), True)
                assert domains == direct_pair_replay(rows, len(GLYPHS))
                for component, states in domains.items():
                    p = len(orbit(forward, component[0]))
                    assert all(len(orbit(forward, glyph)) == p for glyph in component)
                    assert (p, q % p) in states
                if q == 0:
                    assert all(any(phase == 0 for _, phase in states) for states in domains.values())

                corrupt = list(samples[1])
                # Split a repeated raw glyph, or merge two if every glyph is distinct.
                maxim = observed(b, samples[1])[1]
                repeating = next((k for k, g in enumerate(maxim) if g in maxim[:k]), None)
                if repeating is None:
                    raw = b.maxim.start + 2
                    replacement = maxim[0]
                else:
                    raw = b.maxim.start + repeating + 1
                    replacement = next(g for g in GLYPHS if g not in maxim)
                corrupt[raw] = revalue(corrupt[raw], replacement)
                malformed = reconstitute(tuple(corrupt), coordinates[b.panel], shapes[b.panel])
                assert not same_shape(observed(a, samples[0])[1], observed(b, malformed)[1])
                controls.append({"layout": layout, "partition": partition, "phase": q,
                                 "changed_body_cell": raw - 1, "components": len(domains)})
    return controls


def oracle(rows, size):
    phases = range(lcm(*range(1, size + 1)))
    for forward in permutations(range(size)):
        for phase in phases:
            mapping, inverse = {}, {}
            for glyph, letter, t, side in rows:
                corrected = replay_location(forward, glyph, t + side * phase)
                if mapping.setdefault(letter, corrected) != corrected or inverse.setdefault(corrected, letter) != letter:
                    break
            else:
                return True
    return False


def toy_qualification():
    rng = Random(SEED + 1)
    summary = Counter()
    for i in range(160):
        size = i % 5 + 2
        names = "ABCDEF"[:size]
        width = rng.randrange(3, 8)
        text = rng.choices(names, k=width)
        order = rng.sample(range(size), size)
        chart = dict(zip(names, order))
        planted = i % 4 < 2
        p = permutation((size,) if i % 4 == 0 else (1, size - 1), rng)
        phase = rng.randrange(lcm(*range(1, size + 1)))
        rows = []
        for side in (0, 1):
            clocks = sorted(rng.sample(range(12), width))
            for t, letter in zip(clocks, text):
                glyph = clock_emission(p, chart[letter], t + side * phase) if planted else rng.randrange(size)
                rows.append((glyph, letter, t, side))
        expected = oracle(rows, size)
        possible = residue_domains(rows, size, True)
        assert possible == direct_pair_replay(rows, size)
        admitted = all(possible.values())
        assert not planted or expected
        assert not expected or admitted
        summary[("exact" if expected else "infeasible", "kept" if admitted else "rejected")] += 1
    return {f"{a} {b}": count for (a, b), count in summary.items()}


def label_domains(domains):
    return [{"component_glyphs": glyphs, "options": sorted(states)}
            for glyphs, states in domains.items()]


def census(indexed, physical, trials):
    counts, weak_survivors, survivors = defaultdict(Counter), [], []
    _, branches = branch_labels(indexed)
    cache = {}
    for trial in trials:
        panel = indexed[trial.panel]
        wells = observed(trial, panel)
        all_points = points(trial, panel)
        assert all_points == points(trial, physical[trial.panel])
        n = len(trial.title.text)
        title, maxim = all_points[:n], all_points[n:]
        domains = [local_domains(items, len(GLYPHS)) for items in (title, maxim, all_points)]
        county = counts[trial.layout]
        county["local_n"] += 1
        for label, domain in zip(("title", "maxim", "joint"), domains):
            county["local_any_" + label] += all(domain.values())
            county["local_83_" + label] += all((83, 0) in vals for vals in domain.values())
        cache[trial] = (wells, all_points, all(domains[-1].values()))

    for layout in LAYOUTS:
        cohort = [trial for trial in trials if trial.layout == layout]
        for a, b in combinations(cohort, 2):
            if branches[a.panel] == branches[b.panel]:
                continue
            counts[layout]["cross_branch_pairs"] += 1
            av, ap, ac = cache[a]
            bv, bp, bc = cache[b]
            title = same_shape(av[0], bv[0])
            maxim = same_shape(av[1], bv[1])
            counts[layout]["title_shape"] += title
            counts[layout]["maxim_shape"] += maxim
            if not (title and maxim):
                continue
            counts[layout]["both_shapes"] += 1
            weak_survivors.append({"pair": (a.key, b.key), "both_local": ac and bc})
            if not ac or not bc:
                continue
            rows = ap + tuple((g, c, t, 1) for g, c, t, _ in bp)
            domains = residue_domains(rows, len(GLYPHS), True)
            assert domains == direct_pair_replay(rows, len(GLYPHS))
            shared = all(any(q == 0 for _, q in values) for values in domains.values())
            free = all(domains.values())
            if ((a.title.start == b.title.start and av[0] != bv[0])
                    or (a.maxim.start == b.maxim.start and av[1] != bv[1])):
                assert not shared
            counts[layout]["paired_component_tests"] += 1
            counts[layout]["paired_common_reset"] += shared
            counts[layout]["paired_free_phase"] += free
            survivors.append({"pair": (a.key, b.key), "common_reset": shared, "free_phase": free,
                              "domains": label_domains(domains) if not free else None})

    bare = Counter()
    bare_survivors = []
    for i, panel in enumerate(physical):
        for start in range(len(panel) - len(MAXIM)):
            clocks = Span(start, MAXIM).clocks()
            rows = tuple((panel[t+1].glyph, c, t, 0) for t, c in zip(clocks, MAXIM))
            domains = local_domains(rows, len(GLYPHS))
            any_cycle = all(domains.values())
            single = all((83, 0) in states for states in domains.values())
            bare.update({"windows": 1, "any": int(any_cycle), "one83": int(single)})
            if any_cycle:
                bare_survivors.append((PANEL_NAMES[i], start, single))
    return counts, weak_survivors, survivors, bare, bare_survivors


def main():
    before = perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    indexed = load_csv()
    physical, coordinates, shapes = load_physical()
    assert indexed == physical
    trials = menu(indexed)
    verify_menu(physical, trials)
    supplied = control_panels(physical, coordinates, shapes, trials)
    toys = toy_qualification()
    result = census(indexed, physical, trials)
    counts, weak_survivors, survivors, bare, bare_survivors = result
    receipt = {"started_utc": args.started_utc, "seconds": perf_counter() - before,
               "freeze_sha256": freeze_digest("cycles_freeze.md"), "control_seed": SEED,
               "supplied_controls": supplied, "exhaustive_toys": toys,
               "counts": counts, "shape_survivors": weak_survivors, "paired_certificates": survivors,
               "bare": bare, "bare_survivors": bare_survivors}
    (RESULTS / "cycles.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("seconds", receipt["seconds"], "controls", len(supplied), "toys", toys, "bare", bare)
    for key, counts in counts.items():
        print(key, dict(counts))


if __name__ == "__main__":
    main()
