"""Replay annealed weights and compare matched-budget precision diagnostics."""

from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import groupby
import json
from math import ceil, log
from pathlib import Path
from statistics import median
import sys

from equal_replay import PREFIX, panel_log_probabilities
from fiber_report import tiny_fiber, tiny_probability
from primary_report import read_table


def class_log_likelihood(trail, rate):
    augmented = PREFIX + trail[1:]
    rank_probabilities = tuple(panel_log_probabilities(augmented))
    rank_factor = 0.0
    for before, after in zip(trail, trail[1:]):
        a, b = before >= 41, after >= 41
        rank_factor += log(41 + b - (a == b))
    return rank_probabilities[rate] + rank_factor


def finite_annealing():
    maximum = Decimal(0)
    maximum_balance = Decimal(0)
    operations = 0
    template = (52, 0, 1, 52, 1, 0, 52)
    fiber = tiny_fiber(template)
    with localcontext() as ctx:
        ctx.prec = 65
        length = Decimal(len(fiber))
        for q in (Fraction(1, 100), Fraction(1, 10), Fraction(11, 200)):
            target = []
            for word in fiber:
                probability = tiny_probability(word, q)
                target.append(Decimal(probability.numerator) / Decimal(probability.denominator))
            moment = [1 / length for _ in fiber]
            incremental = [w ** (Decimal(1) / 16) for w in target]
            for t in range(1, 17):
                temper = [w ** (Decimal(t) / 16) for w in target]
                kernel = [[Decimal(0) for _ in fiber] for _ in fiber]
                for i in range(len(fiber)):
                    for j in range(len(fiber)):
                        if i != j:
                            kernel[i][j] = min(Decimal(1), temper[j] / temper[i]) / length
                    kernel[i][i] = 1 - sum(kernel[i])
                for i in range(len(fiber)):
                    for j in range(len(fiber)):
                        forward = kernel[i][j] * temper[i]
                        reverse = kernel[j][i] * temper[j]
                        error = abs(forward - reverse) / max(forward, reverse)
                        maximum_balance = max(maximum_balance, error)
                moment = [p * w for p, w in zip(moment, incremental)]
                for _ in range(2):
                    moment = [sum(a * kernel[i][j] for i, a in enumerate(moment)) for j in range(len(fiber))]
                    operations += 1
            exact = sum(target) / length
            maximum = max(maximum, abs(sum(moment) / exact - 1))
        assert max(maximum, maximum_balance) < Decimal("1e-55")
    return {
        "fiber_size": len(fiber),
        "matrix_applications": operations,
        "maximum_relative_normalization_error": str(maximum),
        "maximum_relative_balance_error": str(maximum_balance),
    }


def audit_trails(traces):
    selected = 0
    largest_error = 0.0
    for key, group in groupby(traces, key=lambda row: tuple(int(row[x]) for x in ("arm", "packet", "panel", "rate", "chain"))):
        rows = list(group)
        assert len(rows) == 34
        rate = key[3]
        current_word = bytes.fromhex(rows[0]["trail"])
        graph = Counter(zip(current_word, current_word[1:]))
        current = class_log_likelihood(current_word, rate)
        largest_error = max(largest_error, abs(current - float(rows[0]["log_value"])))
        acc = 0.0
        for t in range(1, 17):
            acc += current / 16
            for step in (0, 1):
                row = rows[1 + (t - 1) * 2 + step]
                assert (int(row["stage"]), int(row["step"])) == (t, step)
                proposal = bytes.fromhex(row["trail"])
                assert proposal[0] == current_word[0] and proposal[-1] == current_word[-1]
                assert Counter(zip(proposal, proposal[1:])) == graph
                logp = class_log_likelihood(proposal, rate)
                largest_error = max(largest_error, abs(logp - float(row["log_value"])))
                uniform = float(row["u"])
                accepted = uniform == 0 or log(uniform) < (t / 16) * (logp - current)
                assert accepted == (row["accept"] == "1")
                if accepted:
                    current = logp
                    current_word = proposal
        last = rows[-1]
        assert int(last["stage"]) == 17 and current_word == bytes.fromhex(last["trail"])
        largest_error = max(largest_error, abs(acc - float(last["log_value"])))
        selected += 1
    assert selected == 24 and largest_error <= 1e-10
    return {"trajectories": selected, "proposed_trails": selected * 32, "maximum_log_error": largest_error}


def main():
    source, audit, output = sys.argv[1:]
    rows = read_table(source)
    assert len(rows) == 96
    groups = {}
    passed = True
    for arm, name in [(0, "mixture"), (1, "fixed")]:
        cases = [row for row in rows if int(row["arm"]) == arm]
        assert len(cases) == 48
        data = {}
        for method, n in [("uniform", 4096), ("annealed", 128)]:
            distances = sorted(abs(float(r[method + "_half0"]) - float(r[method + "_half1"])) for r in cases)
            ess = [float(r[method + "_ess"]) for r in cases]
            data[method] = {
                "median_half_difference": median(distances),
                "p95_half_difference": distances[ceil(0.95 * len(distances)) - 1],
                "minimum_ess_med": median(ess),
                "relative_minimum_ess_med": median(ess) / n,
                "packets_ess_at_least_32": sum(value >= 32 for value in ess),
            }
        annealed = data["annealed"]
        uniform = data["uniform"]
        passes = (annealed["median_half_difference"] <= 0.7 * uniform["median_half_difference"]
                  and annealed["median_half_difference"] <= 0.10
                  and annealed["p95_half_difference"] <= 0.50
                  and annealed["packets_ess_at_least_32"] >= 46)
        data["passes"] = passes
        data["graph_ratio_agreement_median_abs"] = median(
            abs(float(r["annealed_graph"]) - float(r["uniform_graph"])) for r in cases
        )
        passed &= passes
        groups[name] = data
    payload = {
        "qualified": passed,
        "arms": groups,
        "finite_identity": finite_annealing(),
        "native_trace_replay": audit_trails(read_table(audit)),
    }
    Path(output).write_text(json.dumps(payload, indent=2) + "\n")


if __name__ == "__main__":
    main()
