"""Check the saved tails, pilot decisions, and repair census without new Eye nulls."""
from collections import Counter
from fractions import Fraction
from itertools import permutations
import hashlib
import math

import da1743_inputs as inputs
import da1743_run as run


def audit_tails(branch):
    for row in branch["statistics"].values():
        observed = row["count"]
        histogram = {int(count): n for count, n in row["null_histogram"].items()}
        assert sum(histogram.values()) == run.DRAWS
        lower = sum(n for count, n in histogram.items() if count <= observed)
        upper = sum(n for count, n in histogram.items() if count >= observed)
        p = min(Fraction(1), Fraction(2 * (1 + min(lower, upper)), run.DRAWS + 1))
        mean = Fraction(sum(k * n for k, n in histogram.items()), run.DRAWS * branch["arrows"])
        assert (lower, upper) == (row["low"], row["high"])
        assert math.isclose(float(p), row["p"])
        assert math.isclose(float(min(1, run.MULTIPLICITY * p)), row["adjusted_p"])
        assert math.isclose(float(mean), row["null_mean"])
        assert math.isclose(observed / branch["arrows"], row["fraction"])


def audit():
    inputs.clock("audit_begin")
    stage0 = inputs.read(inputs.OUT / "STAGE0.json")
    for row in stage0["input_pins"]:
        assert inputs.pin(row["path"]) == row
    stage1 = inputs.read(inputs.OUT / "STAGE1.json")
    for row in stage1["input_pins"]:
        assert inputs.pin(row["path"]) == row
    sizes = Counter(row["component_sizes"][0] for row in stage1["repairs"])
    assert len(stage1["repairs"]) == sum(sizes.values()) == 940
    assert {str(k): v for k, v in sizes.items()} == stage1["largest_component_histogram"]
    assert all(sum(row["component_sizes"]) == 83 for row in stage1["repairs"])
    assert stage1["minimum_intact_windows"] == min(len(row["intact_parent_windows"])
                                                 for row in stage1["repairs"])
    assert stage1["fits_orbit_bound"] == {
        group: sum(n for size, n in sizes.items() if size <= bound)
        for group, bound in stage1["group_orbit_max"].items()
    }

    pilot = inputs.read(inputs.OUT / "PILOT.json")
    assert pilot["protocol"] == inputs.pin(inputs.OUT / "PROTOCOL.json")
    weak = pilot["plants"][0]
    assert weak["dose"] == run.WEAK_DOSE
    for name, total in weak["detections"].items():
        cohort = weak["cases"]
        assert len(cohort) == run.PILOT_SIZE
        assert sum(row["detected"][name] for row in cohort) == total
        average = sum(row["branches"][name]["statistics"]["equal_2"]["fraction"] for row in cohort)
        assert math.isclose(average / len(cohort), weak["mean_planted_equality"][name])
    assert len(pilot["sham"]) == run.PILOT_SIZE
    assert sum(row["any_hit"] for row in pilot["sham"]) == pilot["sham_false_alarms"]
    assert pilot["passed"] == (weak["detections"]["primary"] >= 8 and pilot["sham_false_alarms"] <= 1)
    assert len({row["simulated_packet_sha256"] for row in weak["cases"] + pilot["sham"]}) == 20

    # Each nonself pair has this exact marginal under a uniform global bijection.
    exact = [0] * 6
    n = len(run.BANK) * (len(run.BANK) - 1)
    for a, b in permutations(run.BANK, 2):
        left = (a // 25, a // 5 % 5, a % 5)
        right = (b // 25, b // 5 % 5, b % 5)
        for i, (u, v) in enumerate(zip(left, right)):
            gap = abs(u - v)
            exact[i] += gap == 0
            exact[i + 3] += gap in (0, 1, 4)
    expected = dict(zip(run.STATISTICS, (k / n for k in exact), strict=True))

    # Check the conditional generator on fixed toy counts without opening another Eye draw.
    strata = [list(range(32)), list(range(32, 81)), [81], [82]]
    conditional = run.permutations(1743060000, strata)
    reference = list(run.BANK)
    assert all(sorted(draw) == reference for draw in conditional.tolist())
    for group in strata:
        assert (run.np.sort(conditional[:, group], axis=1) == group).all()
    assert len({tuple(row[:32]) for row in conditional[:32].tolist()}) == 32

    eye = inputs.read(inputs.OUT / "EYE.json")
    audited = 0
    if eye["measured"]:
        assert pilot["passed"] and eye["pilot"] == inputs.pin(inputs.OUT / "PILOT.json")
        assert eye["protocol"] == pilot["protocol"]
        for name, branch in eye["by_branch"].items():
            audit_tails(branch)
            hits = [k for k, row in branch["statistics"].items() if row["adjusted_p"] <= run.ALPHA]
            assert set(hits) == set(eye["adjusted_hits"][name])
            audited += len(branch["statistics"])
        returns = eye["return_coordinates"]
        assert len(returns) == len({tuple(r) for r in returns}) == 138
        assert eye["by_branch"]["returns"]["arrows"] == 2 * len(returns)
        conditional_eye = eye["count_preserving"]
        assert (conditional_eye is not None) == any(eye["adjusted_hits"].values())
        if conditional_eye:
            for branch in conditional_eye["by_branch"].values():
                audit_tails(branch)
                audited += len(branch["statistics"])
    inputs.write("AUDIT", dict(
        input_pins_verified=True, histogram_tails_recomputed=audited,
        repair_counts_recomputed=len(stage1["repairs"]), independent_pilot_totals=True,
        exact_uniform_expectation=expected, toy_conditional_permutations=len(conditional),
        toy_conditional_sha256=hashlib.sha256(conditional.tobytes()).hexdigest(),
        fresh_eye_null_draws=0))
    inputs.clock("audit_checkpoint", histogram_tails=audited)


if __name__ == "__main__":
    audit()
