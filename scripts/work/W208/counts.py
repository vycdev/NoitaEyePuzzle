"""W208 follow-up C: a reversible null with the nominated axis margins fixed."""

import random
from collections import Counter
from fractions import Fraction
from itertools import combinations
from time import perf_counter

from geometry import MENU, RESIDUES, Panel, csv_labels, load_geometry, write_receipt
from phase import phase_panel
from screen import ARMS, SHUFFLES, adjacent_distinct, plants, training_counts

STEPS = 512
MIN_MOVED = 300


class SwapGeometry:
    def __init__(self, panel):
        windows = []
        incident = [set() for _ in range(panel.size)]
        for axis, paths in enumerate(panel.windows):
            for path in paths:
                a, b, c = path.cells
                for cell in (a, b, c):
                    incident[cell].add(len(windows))
                windows.append((a, b, c, 2 * axis + path.orientation))
        self.windows = windows
        self.pairs = []
        for group in panel.strata:
            for left, right in combinations(group, 2):
                edges = {left - 1, left, right - 1, right}
                edges = tuple(sorted(index for index in edges if 0 <= index < panel.size - 1))
                self.pairs.append((left, right, edges, tuple(windows[i] + (i,)
                                  for i in sorted(incident[left] | incident[right]))))


class State:
    def __init__(self, geometry, chart, labels):
        self.geometry = geometry
        pupil, self.order = MENU[chart]
        self.labels = labels.copy()
        self.roles = [RESIDUES[pupil][label] for label in labels]
        self.flags = [self.accepted(a, b, c) for a, b, c, _ in geometry.windows]

    def accepted(self, a, b, c):
        o, v, arg = self.order
        roles = self.roles
        return roles[a] == o and roles[b] == v and roles[c] == arg

    def margin(self):
        counts = [0] * 4
        for flag, (_, _, _, group) in zip(self.flags, self.geometry.windows):
            counts[group] += flag
        return counts

    def swap(self, option):
        left, right, edges, affected = option
        labels, roles = self.labels, self.roles
        if labels[left] == labels[right]:
            return 0
        labels[left], labels[right] = labels[right], labels[left]
        if any(labels[edge] == labels[edge + 1] for edge in edges):
            labels[left], labels[right] = labels[right], labels[left]
            return 0
        if roles[left] == roles[right]:
            return 1
        roles[left], roles[right] = roles[right], roles[left]
        deltas = [0] * 4
        toggles = []
        o, v, arg = self.order
        flags = self.flags
        for a, b, c, group, index in affected:
            new = roles[a] == o and roles[b] == v and roles[c] == arg
            old = flags[index]
            if new != old:
                deltas[group] += 1 if new else -1
                toggles.append(index)
        if any(deltas):
            roles[left], roles[right] = roles[right], roles[left]
            labels[left], labels[right] = labels[right], labels[left]
            return 0
        for index in toggles:
            flags[index] = not flags[index]
        return 2


def walk(geometry, chart, initial, rng, initial_margin):
    state = State(geometry, chart, initial)
    assert state.margin() == initial_margin
    pair_count = len(geometry.pairs)
    counts = [0] * 3
    for _ in range(STEPS):
        choice = rng.randrange(2 * pair_count)
        if choice < pair_count:
            result = state.swap(geometry.pairs[choice])
            counts[0] += 1
            counts[1] += result > 0
            counts[2] += result == 2
    assert state.margin() == initial_margin
    assert adjacent_distinct(state.labels)
    return state.labels, state.roles, counts


def kernel_toy():
    points = {(col * 18, row * 6): 3 * row + col for row in range(3) for col in range(3)}
    panel = Panel("toy", 9, (points, {}))
    geometry = SwapGeometry(panel)
    chart = 0
    states = []
    for ones in combinations(range(9), 3):
        for twos in combinations(sorted(set(range(9)).difference(ones)), 3):
            values = tuple(25 if i in ones else 50 if i in twos else 0 for i in range(9))
            if adjacent_distinct(values):
                states.append(values)

    def direct_margin(values):
        targets = [0, 25, 50]
        return [sum([values[i] for i in indices] == targets for indices in paths)
                for paths in ([[3 * row + i for i in range(3)] for row in range(3)], [],
                              [[col + 3 * i for i in range(3)] for col in range(3)], [])]

    transitions = {}
    for values in states:
        counts = Counter({values: len(geometry.pairs)})
        expected = direct_margin(values)
        for option in geometry.pairs:
            state = State(geometry, chart, list(values))
            assert state.margin() == expected
            state.swap(option)
            actual = tuple(state.labels)
            proposed = list(values)
            left, right = option[:2]
            proposed[left], proposed[right] = proposed[right], proposed[left]
            if not adjacent_distinct(proposed) or direct_margin(proposed) != expected:
                proposed = values
            assert actual == tuple(proposed) and state.margin() == expected
            counts[actual] += 1
        assert sum(counts.values()) == 2 * len(geometry.pairs)
        transitions[values] = counts
    assert all(transitions[other][values] == count
               for values, distribution in transitions.items() for other, count in distribution.items())
    return {"states": len(states), "count_strata": len({tuple(direct_margin(values)) for values in states}),
            "proposals_enumerated": len(states) * len(geometry.pairs) * 2}


def increment(totals, items):
    for index, item in enumerate(items):
        totals[index] += item


def count_packet(panels, swaps, packet, seed, *, detail=False):
    training = training_counts(panels, packet)
    chart = training.index(max(training))
    pupils = RESIDUES[MENU[chart][0]]
    rng = random.Random(seed)
    original_labels = packet[6:]
    original_roles = [[pupils[label] for label in row] for row in original_labels]
    original = [phase_panel(panel, labels, chart, detail) for panel, labels in zip(panels[6:], original_labels)]
    margins = [State(swap, chart, labels).margin() for swap, labels in zip(swaps, original_labels)]
    statistic = sorted(value for _, value in original)[-2]
    counters = [[0] * 3 for _ in swaps]
    ancestors = []
    for swap, labels, margin, counts in zip(swaps, original_labels, margins, counters):
        ancestor, _, accepted = walk(swap, chart, labels, rng, margin)
        ancestors.append(ancestor)
        increment(counts, accepted)
    moved = [0] * len(swaps)
    exceed = 0
    traces = []
    for _ in range(SHUFFLES):
        local = []
        replay_labels = []
        for index, (panel, swap, ancestor, margin) in enumerate(zip(panels[6:], swaps, ancestors, margins)):
            endpoint, roles, accepted = walk(swap, chart, ancestor, rng, margin)
            increment(counters[index], accepted)
            moved[index] += roles != original_roles[index]
            _, value = phase_panel(panel, endpoint, chart)
            local.append(value)
            if detail:
                replay_labels.append(bytes(endpoint).hex())
        null_value = sorted(local)[-2]
        exceed += null_value >= statistic
        if detail:
            traces.append([str(null_value), replay_labels])
    p = Fraction(exceed + 1, SHUFFLES + 1)
    movable = sum(count >= MIN_MOVED for count in moved) >= 2
    rows = [row for row, _ in original]
    result = {"seed": seed, "chart": chart, "training_counts": training, "statistic": str(statistic),
              "orientation_margins": margins, "positive_local_margins": sum(row["qualifies"] for row in rows),
              "crossings": [row["crossings"] for row in rows], "local_margins": [row["local_margin"] for row in rows],
              "move_draws": moved, "proposal_actual_role_change_counts": counters, "ge": exceed,
              "p": float(p), "movable": movable, "passes": movable and statistic > 0 and p <= Fraction(1, 20)}
    if detail:
        result["heldout"] = rows
        result["ancestors"] = [bytes(ancestor).hex() for ancestor in ancestors]
        result["endpoints"] = traces
    return result


def assess(panels, swaps, deadline, plant_seed, null_seed, limit):
    results = []
    dense = limit == 5
    for index, known, _, locations, packets in plants(panels, seed=plant_seed, heldout_limit=limit):
        if perf_counter() >= deadline:
            break
        arms = {}
        for arm_index, (name, packet) in enumerate(zip(ARMS, packets)):
            if not dense and arm_index > 0:
                break
            null = null_seed + (3 * index + arm_index if dense else index)
            arms[name] = count_packet(panels, swaps, packet, null)
        assert all(len(motifs) == (5 if i < 6 else limit) for i, motifs in enumerate(locations))
        results.append({"case": index, "planted_chart": known, "arms": arms})
        print(f"Dose {limit} case {index:02} " + " ".join(
            name + "=" + f"{row['p']:.4f}/{row['positive_local_margins']}" for name, row in arms.items()), flush=True)
    completed = len(results) == 24
    passes = {name: sum(row["arms"][name]["passes"] for row in results)
              for name in (ARMS if dense else ARMS[:1])}
    calibrated = dense and completed and passes[ARMS[0]] >= 18 and all(passes[name] <= 2 for name in ARMS[1:])
    return {"dose": limit, "plant_seed": plant_seed, "null_seed": null_seed, "passes": passes,
            "completed": completed, "calibrated": calibrated, "cases": results}


def main():
    start = perf_counter()
    deadline = start + 2400
    panels = load_geometry()
    swaps = [SwapGeometry(panel) for panel in panels[6:]]
    toy = kernel_toy()
    print({"kernel_toy": toy}, flush=True)
    cohorts = ((5, 2083010, 2083020), (1, 2084010, 2084020), (3, 2085010, 2085020))
    for limit, plant_seed, null_seed in cohorts:
        stage_start = perf_counter()
        result = assess(panels, swaps, deadline, plant_seed, null_seed, limit)
        result["elapsed_seconds"] = perf_counter() - stage_start
        result["steps"] = STEPS
        result["toy"] = toy
        write_receipt(f"counts_dose{limit}.json", result)
        print({key: result[key] for key in ("dose", "passes", "completed", "calibrated", "elapsed_seconds")}, flush=True)
    if perf_counter() < deadline:
        start = perf_counter()
        eye = count_packet(panels, swaps, csv_labels(panels), 2083220, detail=True)
        eye["elapsed_seconds"] = perf_counter() - start
        eye["steps"] = STEPS
        write_receipt("counts_eye.json", eye)
        print({key: eye[key] for key in ("p", "statistic", "movable", "passes", "elapsed_seconds")}, flush=True)


if __name__ == "__main__":
    main()
