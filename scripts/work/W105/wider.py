"""Extend the crop model to its length-only compatibility bound."""

import json
from itertools import permutations, product
import random

import cut_model as model
import independent
import run


CAP = 30
WIDTHS = range(33, 102)
PER_WIDTH_SECONDS = 15
CONTROL_WIDTHS = (40, 67, 87, 100)


class SharedLimit:
    def __init__(self, budget, seconds):
        self.budget = budget
        self.deadline = budget.elapsed() + seconds

    def check(self):
        self.budget.check()
        if self.budget.elapsed() >= self.deadline:
            raise model.Capped


def pair_domains():
    axis_by_domain = {}
    for axis in range(3):
        for one, two in product(range(5), repeat=2):
            pattern = [one, two]
            pattern.insert(axis, None)
            axis_by_domain[model.domain(tuple(pattern), 5)] = axis
    return axis_by_domain


PAIR_AXIS = pair_domains()


def projection_lower_bound(candidate):
    pair_counts = [0, 0, 0]
    for group in candidate.partial:
        absent_axis = PAIR_AXIS.get(group)
        if absent_axis is not None and not candidate.forced & group:
            pair_counts[absent_axis] += 1
    return model.count_bits(candidate.forced) + max(pair_counts)


def check_lower_bound(candidate, reference, lower):
    """Rebuild the claimed disjoint packing with explicitly listed words."""
    disjoint_pair_groups = [[], [], []]
    for group in reference.domains:
        if len(group) != 5 or not reference.forced.isdisjoint(group):
            continue
        coordinates = list(zip(*(independent.words(5)[word_id] for word_id in group)))
        changing = [axis for axis, values in enumerate(coordinates) if len(set(values)) == 5]
        assert len(changing) == 1
        disjoint_pair_groups[changing[0]].append(group)
    for groups in disjoint_pair_groups:
        assert sum(map(len, groups)) == len(frozenset().union(*groups))
    assert lower == len(reference.forced) + max(map(len, disjoint_pair_groups))


def seam_phases(bodies, width):
    return [3 * width - min(2 * width, len(body)) for body in bodies]


def seam_forced(bodies, width, phases):
    assert all(len(body) <= 5 * width for body in bodies)
    forced = 0
    for digits, phase in zip(bodies, phases):
        assert model.project(digits, width, phase).complete == 0
        expected = max(0, len(digits) - 4 * width)
        first = 6 * width - phase - width
        known_columns = [
            25 * digits[first - 2 * width + col] + 5 * digits[first - width + col] + digits[first + col]
            for col in range(expected)
        ]
        forced |= sum(1 << word for word in set(known_columns))
    return forced


def cores():
    """List cyclic Latin cores up to simultaneous coordinate shifts and scaling."""
    alphabet = range(5)
    for first_tail in permutations((2, 3, 4)):
        first = (0, 1) + first_tail
        for second_tail in permutations((1, 2, 3, 4)):
            second = (0,) + second_tail
            for symbols in permutations(alphabet):
                yield sum(1 << (25 * a + 5 * b + symbols[(first[a] + second[b]) % 5])
                          for a, b in product(alphabet, repeat=2))


def construct(bodies, width, budget, fixed_core=False):
    if max(map(len, bodies)) > 5 * width:
        return None
    phases = seam_phases(bodies, width)
    forced = seam_forced(bodies, width, phases)
    latin = next(cores())
    masks = (latin,) if fixed_core else cores()
    for core in masks:
        budget.check()
        proposal = forced | core
        if model.count_bits(proposal) <= CAP:
            return {"phases": phases, "catalogue": sorted(run.unpack(proposal))}
    return None


def inspect_width(bodies, width, budget, try_construction=True):
    first, second = run.collect(bodies, width, budget)
    lower_table = []
    primary = []
    reference = []
    for projections, checks in zip(first, second):
        lower = [projection_lower_bound(candidate) for candidate in projections]
        for candidate, check, bound in zip(projections, checks, lower):
            check_lower_bound(candidate, check, bound)
        primary.append([candidate for candidate, bound in zip(projections, lower) if bound <= CAP])
        reference.append([candidate for candidate, bound in zip(checks, lower) if bound <= CAP])
        lower_table.append(lower)
    minima = [min(lower) for lower in lower_table]
    row = {
        "width": width,
        "local_minima": minima,
        "local_survivors": list(map(len, primary)),
    }
    if not all(primary):
        return dict(row, status="excluded_local", witness=None)
    try:
        witness = construct(bodies, width, budget) if try_construction else None
        if witness:
            columns = run.check_witness(bodies, width, CAP, witness)
            return dict(row, status="compatible_latin_core", witness=witness, replayed_columns=columns)
        witness, counts = model.solve(primary, CAP, budget)
        if witness:
            columns = run.check_witness(bodies, width, CAP, witness)
            return dict(row, status="compatible_search", witness=witness, replayed_columns=columns, **counts)
        assert not independent.feasible(reference, CAP, budget)
        return dict(row, status="excluded_joint", witness=None, **counts)
    except model.Capped:
        return dict(row, status="unknown", witness=None)


def controls(budget):
    rows = []
    for case, width in enumerate(CONTROL_WIDTHS):
        bodies, truth, _ = run.make_plants(50 + case, width, 27 + 3 * (case % 2))
        # This control uses the supplied phase only. It guarantees the extra
        # local filter cannot reject legal phases and validates literal replay.
        bounds = []
        for digits, phase in zip(bodies, truth["phases"]):
            main = model.project(digits, width, phase)
            check = independent.project(digits, width, phase)
            lower = projection_lower_bound(main)
            check_lower_bound(main, check, lower)
            assert lower <= len(truth["catalogue"])
            bounds.append(lower)
        rows.append({"width": width, "fixed_phase_lower_bounds": bounds,
                     "replayed_columns": run.check_witness(bodies, width, CAP, truth)})

    arbitrary = []
    for case in range(4):
        rng = random.Random(105901 + case)
        bodies = [bytes(rng.randrange(5) for _ in range(3 * n)) for n in run.LENGTHS]
        witness = construct(bodies, 101, budget, fixed_core=True)
        assert witness
        arbitrary.append({"case": case, "catalogue_size": len(witness["catalogue"]),
                          "replayed_columns": run.check_witness(bodies, 101, CAP, witness)})
    return {"known_legal": rows, "arbitrary_digits": arbitrary}


def main():
    previous = json.loads((run.RESULTS / "EYE.json").read_text())
    assert not previous["unknown_widths"]
    budget = model.Budget(1200 - previous["seconds_cpu_combined"])
    control_rows = controls(budget)
    bodies, hashes = run.load_eyes()
    assert hashes == previous["input_sha256"]
    theorem_width = min(
        width for width in WIDTHS
        if max(map(len, bodies)) <= 5 * width
        and sum(max(0, len(body) - 4 * width) for body in bodies) <= CAP - 25
    )
    assert theorem_width == 101
    theorem = construct(bodies, theorem_width, budget, fixed_core=True)
    assert theorem
    theorem_columns = run.check_witness(bodies, theorem_width, CAP, theorem)

    rows = []
    for width in WIDTHS:
        segment = SharedLimit(budget, PER_WIDTH_SECONDS)
        try:
            row = inspect_width(bodies, width, segment)
        except model.Capped:
            row = {"width": width, "status": "unknown", "witness": None}
        rows.append(row)
        print(width, row["status"], row.get("local_minima"), flush=True)
        if row["witness"] or budget.elapsed() >= budget.seconds:
            break
    result = {
        "controls": control_rows,
        "rows": rows,
        "widths_not_screened": list(WIDTHS[len(rows):]),
        "per_width_cpu_seconds": PER_WIDTH_SECONDS,
        "theorem_width": theorem_width,
        "theorem_witness": theorem,
        "theorem_replayed_columns": theorem_columns,
        "seconds_cpu_followup": budget.elapsed(),
        "seconds_cpu_combined": previous["seconds_cpu_combined"] + budget.elapsed(),
    }
    run.save(run.RESULTS / "WIDER.json", result)


if __name__ == "__main__":
    main()
