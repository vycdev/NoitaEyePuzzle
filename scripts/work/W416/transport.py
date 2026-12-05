"""Diagnose phase-only, independently named, and varying-offset continuations."""

from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from time import perf_counter

from scripts.work.W416 import phase_replay
from scripts.work.W416 import replay as audit

RANKS = 83


def shift_domain(left, right, modulus=RANKS):
    inverse = {rank: token for token, rank in left.items()}
    explicit = {
        shift for shift in range(modulus)
        if all(left.get(token, (rank - shift) % modulus) == (rank - shift) % modulus
               and inverse.get((rank - shift) % modulus, token) == token
               for token, rank in right.items())
    }
    # Independent difference constraints: vertex equality pins a difference,
    # and every unequal-token collision forbids a difference.
    allowed = set(range(modulus))
    for (a, x), (b, y) in product(left.items(), right.items()):
        offset = (y - x) % modulus
        if a == b:
            allowed.intersection_update({offset})
        else:
            allowed.discard(offset)
    assert explicit == allowed
    return explicit


def extract(tape, declaration):
    teacher, full, tails = [], [], []
    for spans, codes in declaration:
        groups = [defaultdict(dict), defaultdict(dict)]
        inv = [defaultdict(dict), defaultdict(dict)]
        status = [True, True]
        for j, ((panel, start, stop), line) in enumerate(zip(spans, codes)):
            observed = tape[panel][start:stop]
            for (phase, token), rank in zip(line, observed):
                layers = (1,) if j == 2 else (0, 1)
                for k in layers:
                    if groups[k][phase].get(token, rank) != rank or inv[k][phase].get(rank, token) != token:
                        status[k] = False
                    groups[k][phase][token] = rank
                    inv[k][phase][rank] = token
            if j == 2:
                tails.append(list(zip(line, observed)))
        teacher.append(groups[0] if status[0] else None)
        full.append(groups[1] if status[1] else None)
    return teacher, full, tails


def domains(charts):
    left, right = charts
    return {i: shift_domain(left.get(i, {}), right.get(i, {})) for i in sorted(left.keys() | right.keys())}


def exact_forecasts(teacher, holdout, allowed):
    forecasts = []
    for i, line in enumerate(holdout):
        j = 1 - i
        counts = [0, 0, 0, 0]
        for (phase, token), rank in line:
            lhs = teacher[i].get(phase, {})
            rhs = teacher[j].get(phase, {})
            shift = allowed.get(phase, ())
            if token in lhs:
                counts[0] += 1
                counts[2] += lhs[token] == rank
            elif token in rhs and len(shift) == 1:
                delta, = shift
                counts[1] += 1
                counts[3] += (rhs[token] + (i - j) * delta) % RANKS == rank
        forecasts.append(counts)
    return forecasts


def verify_encode(full, completion):
    for phase, choices in completion.items():
        shift = min(choices)
        left, right = (leg.get(phase, {}) for leg in full)
        chart = dict(left)
        for token, rank in right.items():
            adjusted = (rank - shift) % RANKS
            assert chart.get(token, adjusted) == adjusted
            chart[token] = adjusted
        assert len(chart) == len(set(chart.values()))
        assert all(chart[token] == rank for token, rank in left.items())
        assert all((chart[token] + shift) % RANKS == rank for token, rank in right.items())


def score(tape, declaration):
    teacher, full, holdout = extract(tape, declaration)
    assert all(leg is not None for leg in teacher)
    possible = domains(teacher)
    shared_teacher = all(possible.values())
    result = {"independent_full": all(chart is not None for chart in full), "shifted_teacher": shared_teacher}
    if not shared_teacher:
        return result
    forecasts = exact_forecasts(teacher, holdout, possible)
    result["forecasts"] = forecasts
    if not result["independent_full"]:
        return result
    remaining = domains(full)
    assert all(remaining[i] <= possible[i] for i in remaining if i in possible)
    result["shifted_full"] = all(remaining.values())
    if result["shifted_full"]:
        verify_encode(full, remaining)
        result["continues"] = all(own + cross >= 4 for _, _, own, cross in forecasts)
    return result


def negative_receipt(controls, indexed):
    results = []
    for i, packet in enumerate(controls, 1):
        hits = packet["negative"]["hits"]
        if not hits:
            continue
        truth = {tuple(t["key"]) for t in packet["truth"]}
        original_sites = {tuple(site) for entry in packet["truth"] for site in entry["bad_sites"]}
        notes = []
        for hit in hits:
            handle = tuple(hit)
            declaration = indexed[handle]
            locations = [{(p, j) for spans, _ in declaration for p, a, b in spans[k:k + 1] for j in range(a, b)}
                         for k in range(3)]
            taught = {tag for _, codes in declaration for line in codes[:2] for tag in line}
            taught_mutations = sum((p, index) in original_sites and token in taught
                                   for spans, codes in declaration
                                   for (p, start, stop), line in zip(spans[2:], codes[2:])
                                   for index, token in zip(range(start, stop), line))
            notes.append({"handle": hit, "at_original_setting": handle in truth,
                          "same_clock_and_period": any(handle[:2] == setting[:2] for setting in truth),
                          "at_original_geometry": any(handle[2:] == setting[2:] for setting in truth),
                          "teacher_mutations": len(original_sites & (locations[0] | locations[1])),
                          "holdout_mutations": len(original_sites & locations[2]),
                          "taught_holdout_mutations": taught_mutations})
        results.append({"packet": i, "positive_clock_period": [list(key[:2]) for key in sorted(truth)][0],
                        "negative_score": packet["negative"]["score"], "hit_audits": notes})
    return results


def calibration():
    cells = 0
    for modulus in (3, 5):
        partial = [{}] + [{i: r} for i in (0, 1) for r in range(modulus)]
        partial.extend(dict(enumerate(ranks)) for ranks in permutations(range(modulus), 2))
        for lhs, rhs in product(partial, repeat=2):
            shift_domain(lhs, rhs, modulus)
            cells += 1
    rng = random.Random(41620261209)
    for _ in range(128):
        phases = defaultdict(dict)
        for i in range(2):
            phases[i].update(zip("ABCD", rng.sample(range(RANKS), 4)))
        shifts = rng.sample(range(RANKS), 2)
        left = {i: {a: ranks[a] for a in "AD"} for i, ranks in phases.items()}
        right = {i: {a: (ranks[a] + shifts[i]) % RANKS for a in "ABC"} for i, ranks in phases.items()}
        allowed = domains([left, right])
        assert all(allowed[i] == {shift} for i, shift in enumerate(shifts))
        tails = [
            [((i, token), phases[i][token]) for i in range(2) for token in "BC"],
            [((i, "D"), (phases[i]["D"] + shifts[i]) % RANKS) for i in range(2)],
        ]
        assert exact_forecasts([left, right], tails, allowed) == [[0, 4, 0, 4], [0, 2, 0, 2]]
        complete_left = {i: phases[i] for i in range(2)}
        complete_right = {i: {a: (rank + shifts[i]) % RANKS for a, rank in phases[i].items()} for i in range(2)}
        verify_encode([complete_left, complete_right], domains([complete_left, complete_right]))
    return cells, 128


def main():
    before = perf_counter()
    frozen = audit.load_json(audit.RESULTS / "PHASE.json")
    raw, physical, seams = audit.reconstruct()
    source = phase_replay.release_replay.recompute_tags()
    atlas = list(audit.atlas_rows(raw))
    _, geometry, _, _ = phase_replay.admissible(source, raw, physical, seams, atlas)
    indexed = {(*law, *key): spans for law, rows in geometry.items() for key, spans in rows}
    keys = [tuple(row[0]) for row in frozen["eye"]["rows"]]
    outcomes = [{"handle": key, **score(raw, indexed[key])} for key in keys]
    for key, outcome in zip(keys, outcomes):
        complete = []
        for spans, codes in indexed[key]:
            ranks = sum((tuple(raw[p][a:b]) for p, a, b in spans), ())
            complete.append(phase_replay.compatible(sum(codes, ()), ranks))
        assert all(complete) == outcome["independent_full"]
    qualifying = [row["handle"] for row in outcomes if row.get("continues")]
    pair = next(((a, b) for a, b in combinations(qualifying, 2) if a[:2] == b[:2]
                 and audit.occupied(tuple(span for span, _ in indexed[a]), physical).isdisjoint(
                     audit.occupied(tuple(span for span, _ in indexed[b]), physical))), None)
    controls = audit.load_json(audit.GENERATED / "phase-controls.json")
    supplied = [score(packet["bodies"], indexed[tuple(truth["key"])])
                for packet in controls for truth in packet["truth"]]
    assert all(row["independent_full"] and row["shifted_teacher"] and row["shifted_full"] for row in supplied)
    toy, varying = calibration()
    stage_counts = {k: sum(bool(row.get(k)) for row in outcomes)
                    for k in ("independent_full", "shifted_teacher", "shifted_full", "continues")}
    receipt = {
        "eye_candidate_rows": len(outcomes), "eye_stages": stage_counts, "eye_rows": outcomes,
        "pair": pair, "score": int(bool(qualifying)) + int(bool(pair)),
        "original_planted_phase_witnesses": len(supplied),
        "planted_witnesses_with_identifiable_four_each": sum(row["continues"] for row in supplied),
        "toy_shift_domains": toy, "varying_shift_round_trips": varying,
        "wrong_third_audits": negative_receipt(controls, indexed), "runtime_seconds": perf_counter() - before,
    }
    (audit.RESULTS / "TRANSPORT.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    headline = {key: value for key, value in receipt.items() if key not in ("eye_rows", "wrong_third_audits")}
    headline["wrong_third_hit_counts"] = [len(packet["hit_audits"]) for packet in receipt["wrong_third_audits"]]
    print(json.dumps(headline, indent=2))


if __name__ == "__main__":
    main()
