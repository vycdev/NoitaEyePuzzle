"""Exhaustive single-error menu and localization audit on synthetic prefixes."""

from collections import Counter, defaultdict
from fractions import Fraction
import json
import random
from time import perf_counter

from screen import CASES, DOSES, P, RECEIPTS, SEED, audit, corruption, plants, prefixes


FRESH_SEED = 20261203177
NODOUBLE_SEED = 20261203178
FRESH_CASES = 16
CHART_SHIFT = 17


def no_double_trace(trace, theta, letters, rng):
    state = trace[0][0]
    rows = []
    redraws = 0
    for _, proposal, _ in trace:
        letter = proposal
        if theta[(proposal - state) % P] == 0:
            eligible = [b for b in letters if theta[(b - state) % P] != 0]
            letter = rng.choice(eligible)
            redraws += 1
        target = (state + theta[(letter - state) % P]) % P
        assert target != state
        rows.append((state, letter, target))
        state = target
    return rows, redraws


def first_occurrences(rows):
    first = {}
    for row in rows:
        s, b, _ = row
        first.setdefault((b - s) % P, row)
    return list(first.values())


def witness_degrees_raw(rows, index):
    s, b, t = rows[index]
    shift_counts = [0] * P
    all_shifts = 0
    for other_index, (other_s, other_b, other_t) in enumerate(rows):
        if other_index == index:
            continue
        ds, db, dt = (other_s - s) % P, (other_b - b) % P, (other_t - t) % P
        if ds == dt:
            assert db == ds
            all_shifts += 1
        else:
            same_d = (db - ds) % P
            same_z = (db - dt) % P
            assert same_d and same_z
            shift_counts[same_d] += 1
            shift_counts[same_z] += 1
    return [count + all_shifts for count in shift_counts[1:]]


def summarise_packet(rows, theta, letters, examples):
    chart_rows = [tuple((value + CHART_SHIFT) % P for value in row) for row in rows]
    assert not any(audit(rows).values())
    assert not any(audit(chart_rows).values())
    occupancy = Counter((b - s) % P for s, b, _ in rows)
    z_values = [(y - d) % P for d, y in enumerate(theta)]
    z_inverse = {z: d for d, z in enumerate(z_values)}
    assert len(z_inverse) == P
    totals = {"field": Counter(), "six_letter": Counter()}
    for i, (s, b, _) in enumerate(rows):
        d = (b - s) % P
        repeat = occupancy[d] - 1
        raw = witness_degrees_raw(rows, i)
        assert raw == witness_degrees_raw(chart_rows, i)
        for h, direct in enumerate(raw, start=1):
            new_d = (d + h) % P
            z_blocker = z_inverse[(z_values[d] - h) % P]
            assert len({d, new_d, z_blocker}) == 3
            assert direct == repeat + occupancy[new_d] + occupancy[z_blocker]
            label = (b + h) % P
            menus = ["field"]
            if label in letters:
                menus.append("six_letter")
            for menu in menus:
                stats = totals[menu]
                stats["trials"] += 1
                stats["detected"] += direct > 0
                stats["unique_row"] += direct > 1
                stats["repeated_d_trials"] += repeat > 0
                stats["singleton_d_detected"] += repeat == 0 and direct > 0
                key = f"{menu}/{'detected' if direct else 'escape'}"
                if key not in examples:
                    changed = corruption(rows, i, h)
                    witnesses = audit(changed)
                    pairs = sorted(pair for group in witnesses.values() for pair in group)
                    assert len(pairs) == direct and len(set(pairs)) == direct
                    assert all(i in pair for pair in pairs)
                    examples[key] = {"row_index": i, "before": rows[i], "after": changed[i],
                                     "delta": h, "d": d, "new_d": new_d, "z_blocker": z_blocker,
                                     "rows": len(rows), "witnesses": witnesses}
    assert totals["field"]["trials"] == len(rows) * (P - 1)
    assert totals["six_letter"]["trials"] == len(rows) * (len(letters) - 1)
    return totals


def score(case_number, cohort, trace, theta, letters, aggregate, examples):
    reports = {}
    for dose, rows in prefixes(trace, DOSES):
        for kind, packet in (("physical", rows), ("deduplicated", first_occurrences(rows))):
            key = f"{cohort}/{kind}/{dose}"
            witnesses = {}
            counts = summarise_packet(packet, theta, letters, witnesses)
            reports[key] = counts
            for menu, count in counts.items():
                aggregate[key][menu].update(count)
            for name, witness in witnesses.items():
                examples[key].setdefault(name, {"case": case_number, **witness})
    return reports


def run():
    started = perf_counter()
    totals = defaultdict(lambda: {"field": Counter(), "six_letter": Counter()})
    examples = defaultdict(dict)
    cases = []
    for i, (metadata, theta, trace) in enumerate(plants(SEED, CASES), start=1):
        cases.append({"case": i, **score(i, "primary", trace, theta, metadata["letters"], totals, examples)})

    correction_rng = random.Random(NODOUBLE_SEED)
    fresh_cases = []
    for i, (metadata, theta, trace) in enumerate(plants(FRESH_SEED, FRESH_CASES), start=1):
        letters = metadata["letters"]
        altered, redraws = no_double_trace(trace, theta, letters, correction_rng)
        fresh_cases.append({"case": i, "ordinary_fixed_steps": sum(s == t for s, _, t in trace),
                            "redraws": redraws,
                            **score(i, "fresh", trace, theta, letters, totals, examples),
                            **score(i, "fresh_no_double", altered, theta, letters, totals, examples)})

    baseline = {k: 1 - Fraction((P - k) * (P - k - 1), (P - 1) * (P - 2)) for k in DOSES}
    receipt = {"seeds": {"primary": SEED, "fresh": FRESH_SEED, "no_double": NODOUBLE_SEED},
               "doses": DOSES, "chart_shift": CHART_SHIFT, "cases": cases, "fresh_cases": fresh_cases,
               "totals": totals, "example_audits": examples,
               "singleton_uniform_null_detection": {k: str(v) for k, v in baseline.items()},
               "seconds": perf_counter() - started}
    (RECEIPTS / "coverage.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("totals", "singleton_uniform_null_detection", "seconds")},
                     indent=2))


if __name__ == "__main__":
    run()
