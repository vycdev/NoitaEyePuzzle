"""Run the frozen W208 selector, paired controls, and whole-selector shuffle."""

import argparse
import random
from collections import Counter
from fractions import Fraction
from time import perf_counter

from geometry import MENU, ORDERS, RESIDUES, csv_labels, load_geometry, popcount, write_receipt

ARMS = ("two_axis", "horizontal_only", "role_order")
SHUFFLES = 399
CAP = 4096
ORDER_LOOKUP = [-1] * 27
for rank, (a, b, c) in enumerate(ORDERS):
    ORDER_LOOKUP[9 * a + 3 * b + c] = rank
SIGNATURES = tuple(zip(*RESIDUES))


def adjacent_distinct(labels):
    return all(left != right for left, right in zip(labels, labels[1:]))


def training_counts(panels, packet):
    counts = [0] * len(MENU)
    for panel, labels in zip(panels[:6], packet[:6]):
        for pupil, residues in enumerate(RESIDUES):
            roles = [residues[label] for label in labels]
            cover = [[0] * 6 for _ in range(2)]
            for axis, windows in enumerate(panel.windows):
                masks = cover[axis]
                for window in windows:
                    a, b, c = window.cells
                    order = ORDER_LOOKUP[9 * roles[a] + 3 * roles[b] + roles[c]]
                    if order >= 0:
                        masks[order] |= window.mask
            for order, (horizontal, vertical) in enumerate(zip(*cover)):
                counts[6 * pupil + order] += popcount(horizontal & vertical)
    return counts


def panel_score(panel, labels, setting, detail=False):
    pupil, order = MENU[setting]
    residues = RESIDUES[pupil]
    roles = [residues[label] for label in labels]
    return score_roles(panel, roles, order, detail)


def score_roles(panel, roles, order, detail=False):
    object_role, verb_role, arg_role = order
    accepted = [[], []]
    counts = [[0, 0], [0, 0]]
    coverage = [0, 0]
    interior = [0, 0]
    for axis, windows in enumerate(panel.windows):
        for window in windows:
            a, b, c = window.cells
            if roles[a] == object_role and roles[b] == verb_role and roles[c] == arg_role:
                accepted[axis].append(window)
                counts[axis][window.orientation] += 1
                coverage[axis] |= window.mask
                interior[axis] += window.interior
    cross = coverage[0] & coverage[1]
    crossings = popcount(cross)
    crossed_interior = [sum(window.interior and bool(window.mask & cross) for window in axis)
                        for axis in accepted]
    expectation = panel.expectation(counts)
    excess = crossings - expectation
    qualifies = excess > 0 and crossed_interior[0] > 0
    result = {
        "panel": panel.name,
        "accepted_counts_axis_by_orientation": counts,
        "crossings": crossings,
        "expected": str(expectation),
        "excess": str(excess),
        "interior_starts": interior,
        "crossed_interior_starts": crossed_interior,
        "qualifies": qualifies,
    }
    if detail:
        result["crossing_indices"] = [index for index in panel.eligible if cross & (1 << index)]
        result["accepted_triples"] = [[list(window.cells) for window in axis] for axis in accepted]
        result["interior_triples"] = [[list(window.cells) for window in axis if window.interior]
                                      for axis in accepted]
    return result, excess if qualifies else Fraction()


def score(panels, packet, detail=False):
    training = training_counts(panels, packet)
    setting = training.index(max(training))
    grade = [panel_score(panel, labels, setting, detail)
             for panel, labels in zip(panels[6:], packet[6:])]
    rows, excesses = zip(*grade)
    statistic = sorted(excesses)[-2]
    return setting, training, rows, statistic


def stratified_draw(labels, groups, rng, cap=CAP):
    bags = [[labels[index] for index in group] for group in groups]
    return fill_bags(labels, groups, bags, rng, cap)


def fill_bags(base, groups, bags, rng, cap=CAP):
    candidate = base.copy()
    bags = [bag.copy() for bag in bags]
    for attempt in range(1, cap + 1):
        for group, bag in zip(groups, bags):
            rng.shuffle(bag)
            for index, label in zip(group, bag):
                candidate[index] = label
        if adjacent_distinct(candidate):
            return candidate.copy(), attempt
    raise RuntimeError(f"No-double fill capped after {cap} attempts")


def conditional_groups(panel):
    return panel.strata


def same_bags(groups, first, second):
    return all(Counter(first[i] for i in group) == Counter(second[i] for i in group)
               for group in groups)


def run_packet(panels, packet, seed, *, detail=False, group_rule=conditional_groups,
               drawer=stratified_draw, scorer=score, role_signatures=SIGNATURES):
    assert all(adjacent_distinct(labels) for labels in packet)
    setting, training, panels_score, statistic = scorer(panels, packet, detail)
    rng = random.Random(seed)
    histogram = Counter()
    null_settings = Counter()
    null_rows = []
    moved = [0] * len(panels)
    attempts_sum = 0
    attempts_max = 0
    tail = 0
    groups = [group_rule(panel) for panel in panels]
    for draw_index in range(SHUFFLES):
        draw = []
        for index, (panel, labels, group) in enumerate(zip(panels, packet, groups)):
            try:
                candidate, attempts = drawer(labels, group, rng)
            except RuntimeError as error:
                raise RuntimeError(f"Null seed {seed}, draw {draw_index}, panel {panel.name}") from error
            assert same_bags(group, labels, candidate)
            assert all(candidate[i] == labels[i] for i in panel.excluded)
            moved[index] += any(role_signatures[candidate[i]] != role_signatures[labels[i]] for i in panel.eligible)
            draw.append(candidate)
            attempts_sum += attempts
            attempts_max = max(attempts_max, attempts)
        name, _, held, value = scorer(panels, draw)
        histogram[value] += 1
        null_settings[name] += 1
        tail += value >= statistic
        if detail:
            null_rows.append([name, str(value),
                              [[row["accepted_counts_axis_by_orientation"], row["crossings"],
                                row["interior_starts"], row["crossed_interior_starts"]]
                               for row in held]])
    qualify_count = sum(row["qualifies"] for row in panels_score)
    has_geometry = sum(panel.inventory()["equal_slot_motifs"] > 0 for panel in panels[6:]) >= 2
    movable = sum(count > 0 for count in moved[6:]) >= 2
    p = Fraction(1 + tail, 1 + SHUFFLES)
    result = {
        "setting": setting,
        "training_counts": training,
        "training_ties": [i for i, count in enumerate(training) if count == max(training)],
        "heldout": panels_score,
        "statistic": str(statistic),
        "null_shuffles": SHUFFLES,
        "null_seed": seed,
        "null_ge_observed": tail,
        "inclusive_p": float(p),
        "null_selected_counts": sorted(null_settings.items()),
        "null_statistic_counts": [[str(value), count] for value, count in sorted(histogram.items())],
        "null_attempts_total": attempts_sum,
        "null_attempts_max": attempts_max,
        "null_role_movement_draws_per_panel": moved,
        "qualifying_heldout": qualify_count,
        "moves": movable,
        "has_geometry": has_geometry,
        "has_crossing": any(row["crossings"] for row in panels_score),
        "passes": has_geometry and movable and qualify_count >= 2 and p <= Fraction(1, 20),
    }
    if detail:
        result["null_rows"] = null_rows
    return result


def choose_motifs(panel, rng, limit):
    candidates = panel.motifs()
    rng.shuffle(candidates)
    chosen = []
    used = 0
    for h, v, slot in candidates:
        mask = h.mask | v.mask
        if not (mask & used):
            chosen.append((h, v, slot))
            used |= mask
            if len(chosen) == limit:
                break
    return chosen


def motif_roles(motifs, order, arm, phase):
    assignments = {}
    if arm == "role_order":
        order = tuple((role + phase) % 3 for role in order)
    for h, v, slot in motifs:
        vertical_order = list(order)
        if arm == "horizontal_only":
            left, right = [i for i in range(3) if i != slot]
            vertical_order[left], vertical_order[right] = vertical_order[right], vertical_order[left]
        for cell, role in list(zip(h.cells, order)) + list(zip(v.cells, vertical_order)):
            assert cell not in assignments or assignments[cell] == role
            assignments[cell] = role
    return assignments


def plant_panel(panel, bank, motifs, pupil, order, phase, rng, *, role_lookup=None):
    residues = RESIDUES[pupil] if role_lookup is None else role_lookup
    background = []
    for _ in range(panel.size):
        label = rng.choice(bank)
        while background and label == background[-1]:
            label = rng.choice(bank)
        background.append(label)
    role_banks = [[label for label in bank if residues[label] == role] for role in range(3)]
    quotas = []
    bags = []
    for group in panel.strata:
        count, remainder = divmod(len(group), 3)
        extras = rng.sample(range(3), remainder)
        quota = [count + (role in extras) for role in range(3)]
        quotas.append(quota)
        bags.extend(rng.choices(choices, k=amount) for choices, amount in zip(role_banks, quota))

    panels = []
    for arm in ARMS:
        assigned = motif_roles(motifs, order, arm, phase)
        groups = []
        for group, quota in zip(panel.strata, quotas):
            free = [cell for cell in group if cell not in assigned]
            remaining = Counter(assigned[cell] for cell in group if cell in assigned)
            assert all(remaining[role] <= amount for role, amount in enumerate(quota))
            free_roles = [role for role, amount in enumerate(quota)
                          for _ in range(amount - remaining[role])]
            rng.shuffle(free_roles)
            assert len(free) == len(free_roles)
            assigned.update(zip(free, free_roles))
            groups.extend([cell for cell in group if assigned[cell] == role] for role in range(3))
        labels, _ = fill_bags(background, groups, bags, rng)
        assert all(residues[labels[cell]] == role for cell, role in assigned.items())
        assert all(labels[cell] == background[cell] for cell in panel.excluded)
        panels.append(labels)
    assert all(same_bags(panel.strata, panels[0], alternative) for alternative in panels[1:])
    return panels


def plants(panels, seed=208010, number=24, limit=5, heldout_limit=None):
    rng = random.Random(seed)
    for index in range(number):
        true_chart = rng.randrange(len(MENU))
        pupil, order = MENU[true_chart]
        bank = []
        residues = RESIDUES[pupil]
        for role, size in enumerate((29, 29, 25)):
            bank.extend(rng.sample([label for label in range(125) if residues[label] == role], size))
        phases = [phase for _ in range(3) for phase in rng.sample(range(3), 3)]
        locations = [choose_motifs(panel, rng, limit if i < 6 or heldout_limit is None else heldout_limit)
                     for i, panel in enumerate(panels)]
        arms = [plant_panel(panel, bank, motifs, pupil, order, phase, rng)
                for panel, motifs, phase in zip(panels, locations, phases)]
        yield index, true_chart, phases, locations, list(zip(*arms))


def calibrate(panels, *, seed=208010, null_seed=208020, number=24, limit=5,
              group_rule=conditional_groups):
    scores = []
    for index, true_setting, phases, locations, packets in plants(panels, seed, number, limit):
        rows = [run_packet(panels, packet, null_seed + 3 * index + arm_idx, group_rule=group_rule)
                for arm_idx, packet in enumerate(packets)]
        for row in rows:
            # Keep compact receipts. The exact null is regenerated from the seed.
            del row["null_statistic_counts"]
        scores.append({"index": index, "true_setting": true_setting, "phases": phases,
                       "motif_counts": list(map(len, locations)), "arms": dict(zip(ARMS, rows))})
        print(f"Case {index:02} " + " ".join(
            f"{arm}={row['inclusive_p']:.4f}/{row['qualifying_heldout']}" for arm, row in zip(ARMS, rows)),
              flush=True)
    passes = {name: sum(row["arms"][name]["passes"] for row in scores) for name in ARMS}
    return {"passes": passes, "plant_seed": seed, "null_seed": null_seed, "plant_limit": limit,
            "qualifies": passes[ARMS[0]] >= 18 and all(passes[name] <= 2 for name in ARMS[1:]),
            "scores": scores}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("geometry", "calibrate", "eye"))
    stage = parser.parse_args().stage
    start = perf_counter()
    panels = load_geometry()
    if stage == "geometry":
        receipt = {"menu": MENU, "geometry": [panel.inventory() for panel in panels]}
    elif stage == "calibrate":
        receipt = calibrate(panels)
    else:
        receipt = run_packet(panels, csv_labels(panels), 208030, detail=True)
    receipt["elapsed_seconds"] = perf_counter() - start
    write_receipt(f"{stage}.json", receipt)
    print({key: receipt[key] for key in ("elapsed_seconds", "passes", "inclusive_p", "setting", "statistic")
           if key in receipt})


if __name__ == "__main__":
    main()
