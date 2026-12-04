"""Compute exact conditional power when entire witness keys can appear or disappear."""

import itertools
import json
import math
import signal
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from work.W250.conditional_power import carrier
from work.W250.exact import Budget, Capped, choose_flags, convolve, fractions, paths
from work.W250.frontier import aggregate, bits, local_factors
from work.W250.regrade import PacketDeadline, timeout
from work.W250.screen import OUT, bigrams, dump, maximal_runs, timestamp


def together(first, second):
    return not (set(first[1:]) & set(second[1:]))


def conditional_profiles(run_values, verify):
    budget = Budget()
    factors, schedule_keys = local_factors(run_values, budget)
    graph_paths = tuple(tuple(paths(bigrams(run)) for run in group) for group in run_values)
    flags, proposed = choose_flags(graph_paths)
    reachable = bits(scope for scope, _ in factors)
    keys, comparisons = [], []
    for key, alternatives in proposed.items():
        present = tuple(flags[a] | flags[b] for a, b in alternatives
                        if reachable & flags[a] and reachable & flags[b])
        if present:
            keys.append(key)
            comparisons.append(present)
    assert schedule_keys == [(bits(masks), key[1:], masks) for key, masks in zip(keys, comparisons)]
    samples = Counter({0: 1})
    for _, factor in factors:
        samples = convolve(samples, factor, budget)
    total = sum(samples.values())
    assert total == math.prod(sum(factor.values()) for _, factor in factors)

    projected = Counter()
    marginal = Counter()
    hist = Counter()
    for presence, count in samples.items():
        seen = tuple(i for i, test in enumerate(comparisons) if any(presence & flag == flag for flag in test))
        disjoint = any(together(keys[i], keys[j]) for i, j in itertools.combinations(seen, 2))
        hist[len(seen), disjoint] += count
        flag = bits(1 << i for i in seen)
        projected[flag, len(seen), disjoint] += count
        for i in seen:
            marginal[i] += count
    available_pairs = [(i, j) for i, j in itertools.combinations(sorted(marginal), 2)
                       if together(keys[i], keys[j])]
    mobile = [(Fraction(marginal[i] * marginal[j], total ** 2), i, j) for i, j in available_pairs
              if marginal[i] < total and marginal[j] < total]
    verified = bool(verify or mobile)
    if verified:
        other = aggregate(run_values)
        assert hist == other["histogram"]
    raw_cut = min((score for score, _ in hist
                   if 20 * sum(n for (s, _), n in hist.items() if s >= score) <= total),
                  default=None)
    compound_cut = min((score for score, disjoint in hist
                        if disjoint and 20 * sum(n for (s, d), n in hist.items()
                                                 if s >= score and d) <= total), default=None)
    result = {"total_labelled_trails": total, "score_states": len(projected),
              "any_disjoint_support": bool(available_pairs), "mobile_disjoint_support": bool(mobile),
              "independent_pairings": len(available_pairs), "mobile_pairings": len(mobile),
              "verified": verified, "raw_cut": raw_cut, "compound_cut": compound_cut}
    for name, cut in (("primary", raw_cut), ("compound", compound_cut)):
        result[f"{name}_null_detection"] = fractions(Fraction(sum(
            n for (score, disjoint), n in hist.items() if disjoint and cut is not None and score >= cut
        ), total))
    if not mobile:
        return result
    selectors = (("rarest", min(mobile, key=lambda row: (row[0], keys[row[1]], keys[row[2]]))),
                 ("commonest", min(mobile, key=lambda row: (-row[0], keys[row[1]], keys[row[2]]))))
    for label, (probability, a, b) in selectors:
        required = (1 << a) | (1 << b)
        both = sum(count for (flag, _, _), count in projected.items() if flag & required == required)
        neither = sum(count for (flag, _, _), count in projected.items() if not flag & required)
        assert Fraction(both, total) == probability
        assert Fraction(neither, total) == Fraction((total - marginal[a]) * (total - marginal[b]), total ** 2)
        row = {"keys": (keys[a], keys[b]), "both": fractions(probability),
               "neither": fractions(Fraction(neither, total))}
        for name, cut in (("primary", raw_cut), ("compound", compound_cut)):
            positive = negative = 0
            for (flags_seen, score, disjoint), count in projected.items():
                if disjoint and cut is not None and score >= cut:
                    positive += count * ((flags_seen & required) == required)
                    negative += count * (not flags_seen & required)
            row[name] = {"positive": fractions(Fraction(positive, both)),
                         "erasure": fractions(Fraction(negative, neither))}
        result[label] = row
    return result


def main():
    signal.signal(signal.SIGALRM, timeout)
    started = timestamp()
    clock = perf_counter()
    deadline = clock + 600
    _, runs = maximal_runs()
    packet_rows = []
    reference = json.loads((OUT / "conditional_power.json").read_text(encoding="utf-8"))
    for previous in reference["cases"]:
        case = previous["case"]
        bodies = carrier(case)
        run_values = tuple(tuple(body[lo:hi] for lo, hi in spans) for body, spans in zip(bodies, runs))
        try:
            remaining = deadline - perf_counter()
            if remaining <= 0:
                raise PacketDeadline("aggregate elapsed cap")
            signal.setitimer(signal.ITIMER_REAL, min(12, remaining))
            result = conditional_profiles(run_values, verify=case < 4)
        except (Capped, PacketDeadline) as exc:
            packet_rows.append({"case": case, "complete": False, "cap": str(exc)})
        else:
            packet_rows.append({"case": case, "complete": True, **result})
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
    complete = [row for row in packet_rows if row["complete"]]
    mobile = [row for row in complete if row["mobile_disjoint_support"]]
    summary = {}
    for selector, rule, kind in itertools.product(("rarest", "commonest"), ("primary", "compound"),
                                                   ("positive", "erasure")):
        values = [Fraction(row[selector][rule][kind]["numerator"], row[selector][rule][kind]["denominator"])
                  for row in mobile]
        if values:
            s = (min(values), sum(values) / len(values), max(values))
            summary.setdefault(selector, {}).setdefault(rule, {})[kind] = [float(v) for v in s]
    result = {
        "started_utc": started, "finished_utc": timestamp(), "elapsed_seconds": perf_counter() - clock,
        "complete": len(complete),
        "any_disjoint_support": sum(row["any_disjoint_support"] for row in complete),
        "mobile_disjoint_support": len(mobile), "independent_score_checks": sum(row["verified"] for row in complete),
        "conditional_min_mean_max": summary, "cases": packet_rows,
    }
    dump("conditional_risk.json", result)
    print({k: v for k, v in result.items() if k != "cases"})


if __name__ == "__main__":
    main()
