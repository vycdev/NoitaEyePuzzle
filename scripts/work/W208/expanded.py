"""W208 follow-up E: a full one-pupil direction-to-role chart menu."""

import random
from fractions import Fraction
from itertools import permutations, product
from time import perf_counter

from geometry import ORDERS, csv_labels, load_geometry, popcount, write_receipt
from phase import compact, paired_runs, rotate_tiles
from screen import ARMS, choose_motifs, plant_panel, run_packet, score_roles

DIRECTIONS = tuple(tuple((label // divisor) % 5 for label in range(125)) for divisor in (25, 5, 1))
MAPS = tuple(chart for chart in product(range(3), repeat=5) if len(set(chart)) == 3)
PATTERNS = tuple(tuple(25 * a + 5 * b + c for a, b, c in permutations(range(5), 3)
                       if (mapping[a], mapping[b], mapping[c]) == (0, 1, 2)) for mapping in MAPS)
LOOKUP = {mapping: rank for rank, mapping in enumerate(MAPS)}
N_MAPS = len(MAPS)
RIVALS = tuple(tuple(LOOKUP[tuple(rename[role] for role in mapping)] for rename in ORDERS) for mapping in MAPS)
SEEDS = (2086010, 2086020, 2086120, 2086220, 2086320)
DIGIT_SIGNATURES = tuple(range(125))


def profile(mapping):
    return tuple(sorted(mapping.count(role) for role in range(3)))


def chart_data(setting):
    pupil, rank = divmod(setting, N_MAPS)
    return pupil, MAPS[rank]


def full_train(panels, packet):
    training = [0] * (3 * N_MAPS)
    for panel, labels in zip(panels[:6], packet[:6]):
        for pupil, chart in enumerate(DIRECTIONS):
            digits = [chart[label] for label in labels]
            cover = [[0] * 125 for _ in range(2)]
            for axis, windows in enumerate(panel.windows):
                masks = cover[axis]
                for window in windows:
                    a, b, c = window.cells
                    masks[25 * digits[a] + 5 * digits[b] + digits[c]] |= window.mask
            horizontal, vertical = cover
            for rank, triples in enumerate(PATTERNS):
                h = v = 0
                for t in triples:
                    h |= horizontal[t]
                    v |= vertical[t]
                training[N_MAPS * pupil + rank] += popcount(h & v)
    return training


def expanded_panel(panel, labels, setting, detail=False):
    pupil, rank = divmod(setting, N_MAPS)
    digits = [DIRECTIONS[pupil][label] for label in labels]
    results = {}
    for rival in RIVALS[rank]:
        chart = MAPS[rival]
        roles = [chart[digit] for digit in digits]
        results[rival] = score_roles(panel, roles, (0, 1, 2), detail and rival == rank)
    observed, value = results[rank]
    margin = max(Fraction(), value - max(other for i, (_, other) in results.items() if i != rank))
    observed["local_margin"] = str(margin)
    observed["qualifies"] = margin > 0
    if detail:
        observed["all_orders"] = [
            {"setting": N_MAPS * pupil + i, "accepted_counts_axis_by_orientation": row["accepted_counts_axis_by_orientation"],
             "crossings": row["crossings"], "expected": row["expected"],
             "interior_starts": row["interior_starts"],
             "crossed_interior_starts": row["crossed_interior_starts"],
             "local_score": str(other)}
            for i, (row, other) in sorted(results.items())]
    return observed, margin


def expanded_score(panels, packet, detail=False):
    training = full_train(panels, packet)
    setting = training.index(max(training))
    grade = [expanded_panel(panel, labels, setting, detail)
             for panel, labels in zip(panels[6:], packet[6:])]
    rows, margins = zip(*grade)
    return setting, training, rows, sorted(margins)[-2]


def cases(panels):
    rng = random.Random(SEEDS[0])
    for index in range(24):
        setup = rng.randrange(3 * N_MAPS)
        pupil, mapping = chart_data(setup)
        roles = [mapping[digit] for digit in DIRECTIONS[pupil]]
        sizes = tuple(mapping.count(role) for role in range(3))
        bank = []
        for role, size in enumerate(sizes):
            needed = {1: 25, 2: 29, 3: 33}[size]
            bank.extend(rng.sample([label for label, assigned in enumerate(roles) if assigned == role], needed))
        assert len(set(bank)) == 83
        phases = [phase for _ in range(3) for phase in rng.sample(range(3), 3)]
        locations = [choose_motifs(panel, rng, 5) for panel in panels]
        assert all(len(motifs) == 5 for motifs in locations)
        arms = [plant_panel(panel, bank, motifs, pupil, (0, 1, 2), phase, rng, role_lookup=roles)
                for panel, motifs, phase in zip(panels, locations, phases)]
        yield index, setup, phases, locations, list(zip(*arms))


def qualifies(summary):
    return all(row["moves"] and row["inclusive_p"] <= .025 and row["passes"] for row in summary["grade"])


def paired(panels, packet, label_seed, row_seed, *, details=False):
    first = run_packet(panels, packet, label_seed, scorer=expanded_score, detail=details,
                       role_signatures=DIGIT_SIGNATURES)
    second = run_packet(panels, packet, row_seed, scorer=expanded_score, detail=details,
                        group_rule=paired_runs, drawer=rotate_tiles, role_signatures=DIGIT_SIGNATURES)
    assert first["heldout"] == second["heldout"]
    assert first["training_counts"] == second["training_counts"]
    if details:
        for row in (first, second):
            del row["null_rows"]
        row = compact(first, second)
        return {"label": first, "rotate": second, "passes": qualifies(row)}
    row = compact(first, second)
    del row["training_counts"]
    row["passes"] = qualifies(row)
    return row


def calibrate(panels, deadline):
    reports = []
    for index, known, phases, motifs, packets in cases(panels):
        if perf_counter() >= deadline:
            break
        arms = {}
        for arm_index, (name, packet) in enumerate(zip(ARMS, packets)):
            offset = 3 * index + arm_index
            arms[name] = paired(panels, packet, SEEDS[1] + offset, SEEDS[2] + offset)
        reports.append({"case": index, "true_chart": known, "profile": profile(chart_data(known)[1]),
                        "phases": phases, "motif_counts": list(map(len, motifs)), "arms": arms})
        print(f"Expanded case {index:02} " + " ".join(
            name + "=" + "/".join(f"{grade['inclusive_p']:.4f}" for grade in row["grade"])
            for name, row in arms.items()), flush=True)
    passes = {name: sum(row["arms"][name]["passes"] for row in reports) for name in ARMS}
    complete = len(reports) == 24
    return {"passes": passes, "complete": complete,
            "calibrated": complete and passes[ARMS[0]] >= 18 and all(passes[arm] <= 2 for arm in ARMS[1:]),
            "reports": reports}


def main():
    assert N_MAPS == 150 and set(map(len, PATTERNS)) == {3, 4}
    assert all(len(set(rivals)) == 6 for rivals in RIVALS)
    start = perf_counter()
    panels = load_geometry()
    receipt = calibrate(panels, start + 1800)
    receipt["elapsed_seconds"] = perf_counter() - start
    write_receipt("expanded_calibrate.json", receipt)
    print({"passes": receipt["passes"], "elapsed_seconds": receipt["elapsed_seconds"]}, flush=True)
    if perf_counter() - start < 1800:
        start = perf_counter()
        observed = paired(panels, csv_labels(panels), SEEDS[3], SEEDS[4], details=True)
        observed["nominated_chart"] = chart_data(observed["label"]["setting"])
        observed["menu_size"] = N_MAPS * 3
        observed["elapsed_seconds"] = perf_counter() - start
        write_receipt("expanded_eye.json", observed)
        print({"passes": observed["passes"], "elapsed_seconds": observed["elapsed_seconds"]}, flush=True)


if __name__ == "__main__":
    main()
