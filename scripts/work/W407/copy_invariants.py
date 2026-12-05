"""Check published same-passage premises under the W407 additive clock."""

import itertools
import json
import random
import re
import time
from collections import Counter

from trial import (
    ALPHABET, NAMES, NOTE, RESULT, ROOT, SAMPLES, TITLES, digest, eye_input, menu, replay,
    steps, trace,
)

ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
SEED = 202612054081
PATTERN = re.compile(r"^\| (P\d+) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)")
MOD = 83
FIXED = {
    "one-shot": (34,),
    "repeat-35": (34, 69, 104),
    "regular": (),
    "early-33": (33,),
    "late-35": (35,),
}
STEP_DIFFS = frozenset((a - b) % MOD for a, b in itertools.permutations(steps(TITLES), 2))
ZERO = frozenset([0])


def alignments():
    names = {name[0].upper() + name[-1]: name for name in NAMES}
    pairs = []
    for line in ATLAS.read_text(encoding="utf-8").splitlines():
        match = PATTERN.match(line)
        if match:
            label, a, lo, hi, b, start, stop = match.groups()
            lo, hi, start, stop = [int(value) - 1 for value in (lo, hi, start, stop)]
            assert 0 <= lo < hi and 0 <= start < stop and hi - lo == stop - start
            pairs.append((label, names[a], names[b], lo, start, hi - lo))
    assert [row[0] for row in pairs] == [f"P{i:02d}" for i in range(1, 19)]
    return pairs


def invariants(a, b, length, exceptions):
    equations = []
    for i in range(length - 1):
        x, y = a + i, b + i
        if x not in exceptions and y not in exceptions:
            allowed = ZERO if x % 14 == y % 14 else STEP_DIFFS
            equations.append((i, i + 1, allowed))
    for i in range(length - 14):
        x, y = a + i, b + i
        if {t for t in exceptions if x <= t < x + 14} == {t for t in exceptions if y <= t < y + 14}:
            equations.append((i, i + 14, ZERO))
    return equations


def verify_invariants(a, b, length, exceptions, equations):
    direct = {}
    for i, lag in itertools.chain(((i, 1) for i in range(length - 1)),
                                   ((i, 14) for i in range(length - 14))):
        slots = [0] * 14
        event = Counter()
        for start, sign in ((a + i, 1), (b + i, -1)):
            for t in range(start, start + lag):
                slots[t % 14] += sign
                if t in exceptions:
                    event[t] += sign
        if lag == 1 and (a + i in exceptions or b + i in exceptions):
            continue
        if any(event.values()):
            continue
        if not any(slots):
            direct[i, i + lag] = ZERO
        else:
            assert lag == 1 and sorted(slots) == [-1] + [0] * 12 + [1]
            ranks = steps(TITLES)
            direct[i, i + lag] = frozenset((ranks[i] - ranks[j]) % MOD
                                           for i in range(14) for j in range(14) if i != j)
    assert direct == {(i, j): allowed for i, j, allowed in equations}


def literal(a, b, left, right, traces, checks):
    ranks = tuple((x - y) % MOD for x, y in zip(left, right))
    rightward = {}
    for name in traces:
        phase = traces[name]
        check = checks[name]
        eq = [((x - phase[a + i]) % MOD == (y - phase[b + i]) % MOD)
              for i, (x, y) in enumerate(zip(left, right))]
        independent = [delta == (check[a + i] - check[b + i]) % MOD
                       for i, delta in enumerate(ranks)]
        assert eq == independent
        rightward[name] = sum(eq)
    return rightward


def violations(deltas, rules):
    return sum((deltas[j] - deltas[i]) % MOD not in allowed for i, j, allowed in rules)


def phase_bank(offers, max_length):
    traces = {offer.name: trace(offer, max_length) for offer in offers}
    checks = {offer.name: replay.phases(offer.order, offer.title, offer.count,
                                        offer.repeat, max_length) for offer in offers}
    assert traces == checks
    return traces, checks


def preflight(pairs, offers):
    count = 0
    curves = phase_bank(offers, 135)
    alternate = {o.name: replay.phases(TITLES[5:] + TITLES[:5], o.title, o.count, o.repeat, 135)
                 for o in offers}
    for passage in SAMPLES.values():
        for index, (_, _, _, a, b, length) in enumerate(pairs):
            source = [ALPHABET.index(c) for c in passage[13 * index:13 * index + length]]
            assert len(source) == length
            for phases, rotated in ((curves[0], False), (alternate, True)):
                for name, phase in phases.items():
                    left = [(value + phase[a + i] + (17 if rotated else 0)) % MOD
                            for i, value in enumerate(source)]
                    right = [(value + phase[b + i] + (5 if rotated else 0)) % MOD
                             for i, value in enumerate(source)]
                    delta = [(x - y) % MOD for x, y in zip(left, right)]
                    rules = invariants(a, b, length, FIXED[name])
                    verify_invariants(a, b, length, FIXED[name], rules)
                    assert not violations(delta, rules)
                    if not rotated:
                        assert literal(a, b, left, right, *curves)[name] == length
                    count += 1
    return count


def equality_shape(stream):
    return [stream.index(rank) for rank in stream]


def execute(pairs, wires, labels, curves):
    ranks = {label: rank for rank, label in enumerate(labels)}
    rng = random.Random(SEED)
    report = {}
    null_totals = Counter()
    equation_checks = 0
    for label, left_name, right_name, a, b, length in pairs:
        original_a = tuple(ranks[value] for value in wires[left_name][2 + a:2 + a + length])
        original_b = tuple(ranks[value] for value in wires[right_name][2 + b:2 + b + length])
        assert len(original_a) == len(original_b) == length
        shape = equality_shape(original_b)
        assert equality_shape(original_a) == shape
        classes = list(dict.fromkeys(original_b))
        labelled = []
        for _ in range(99):
            naming = dict(zip(classes, rng.sample(range(MOD), len(classes))))
            permutation = tuple(naming[rank] for rank in original_b)
            assert equality_shape(permutation) == shape
            labelled.append(permutation)
        report[label] = {}
        for trim in (0, 4):
            n = length - 2 * trim
            x, y = a + trim, b + trim
            left = original_a[trim:trim + n]
            schedules = {**FIXED, **{f"single-{t}": (t,) for t in range(135)}}
            banks = {name: invariants(x, y, n, cuts) for name, cuts in schedules.items()}
            for name, cuts in schedules.items():
                verify_invariants(x, y, n, cuts, banks[name])
                equation_checks += len(banks[name])
            records = []
            for right in [original_b, *labelled]:
                right = right[trim:trim + n]
                equal = literal(x, y, left, right, *curves)
                deltas = tuple((a - b) % MOD for a, b in zip(left, right))
                missed = {name: violations(deltas, rules) for name, rules in banks.items()}
                records.append({
                    "literal_agreements": equal,
                    "fixed_cut_violations": {name: missed[name] for name in FIXED},
                    "worst_case_single_cut_violations": min(missed[f"single-{t}"] for t in range(135)),
                })
            eye, *null = records
            report[label][str(trim)] = eye
            report[label][str(trim)]["length"] = n
            for row in null:
                for name, agreed in row["literal_agreements"].items():
                    null_totals[f"{trim}:{name}:literal_full"] += agreed == n
                for name, faults in row["fixed_cut_violations"].items():
                    null_totals[f"{trim}:{name}:invariant_survivors"] += faults == 0
                null_totals[f"{trim}:any_single_cut:invariant_survivors"] += (
                    row["worst_case_single_cut_violations"] == 0
                )
    return report, null_totals, equation_checks


def main():
    started = time.monotonic()
    assert "Follow-up 7 as fixed before running" in NOTE.read_text(encoding="utf-8")
    pairs = alignments()
    offers = menu()[:5]
    controls = preflight(pairs, offers)
    curves = phase_bank(offers, 135)
    wires, labels, _ = eye_input()
    windows, nulls, equation_checks = execute(pairs, wires, labels, curves)
    report = {"atlas": digest(ATLAS), "seed": SEED, "copy_plant_controls": controls,
              "templates_verified_equations": equation_checks, "eye": windows,
              "null_totals": nulls, "seconds": time.monotonic() - started}
    (RESULT / "copy_invariants.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{report['seconds']:.3f} sec", controls, equation_checks)
    for trim in ("0", "4"):
        local = [row[trim] for row in windows.values()]
        print(trim, "copy matches", {
            name: sum(row["literal_agreements"][name] == row["length"] for row in local) for name in FIXED
        })
        print(trim, "minimum violation by fixed placement", {
            name: min(row["fixed_cut_violations"][name] for row in local) for name in FIXED
        })
        print(trim, "min across all single cuts", min(row["worst_case_single_cut_violations"] for row in local))
    print("Null maximum survival count", max(nulls.values()))


if __name__ == "__main__":
    main()
