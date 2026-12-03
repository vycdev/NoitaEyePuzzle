"""Follow-up L. Exact causal history and reset-period update screens."""

import hashlib
import random
import time

from context_update import context
from parity_replay import directed_jump, from_physical_rows
from transducer import direct_graph
from wheel import BinarySystem, LENGTHS, RESULTS, charts, read_csv, unpack_ranks, write_json


SETTINGS = tuple(("history", p) for p in range(1, 5)) + tuple(("clock", p) for p in range(2, 35))


def update_index(ds, jump, kind, amount):
    if kind == "history":
        return context(ds, jump, amount, 0)
    return ds[jump], jump % amount


def observations(traces, kind, amount, common):
    groups = {}
    seen = set()
    for b, trace in enumerate(traces):
        ds, signs = zip(*trace)
        anchor = "start", 0 if common else b
        groups.setdefault(anchor, []).append((b, 0, ds[0], signs[0]))
        seen.update(ds)
        for j in range(len(ds) - 1):
            target = "step", update_index(ds, j, kind, amount), signs[j]
            groups.setdefault(target, []).append((b, j + 1, ds[j + 1], signs[j + 1]))
    return groups, sorted(seen)


def verify_proof(proof, bodies, chart, kind, amount, common):
    lhs, rhs = set(), 0
    receipt = []
    for key, first, second in proof:
        witnesses = []
        for b, j, d, sign in (first, second):
            cells = bodies[b]
            check_d, check_sign = directed_jump(chart, cells[j], cells[j + 1])
            assert (d, sign) == (check_d, check_sign)
            if j:
                prior, current_sign = directed_jump(chart, cells[j - 1], cells[j])
                if kind == "clock":
                    lookup = prior, (j - 1) % amount
                    baseline = j - 1
                else:
                    baseline = max(0, j - 1 - amount)
                    actual = [directed_jump(chart, cells[q], cells[q + 1])[0] for q in range(baseline, j)]
                    lookup = tuple([0] * (amount + 1 - len(actual)) + actual)
                assert key == ("step", lookup, current_sign)
            else:
                baseline = 0
                assert key == ("start", 0 if common else b)
            lhs.symmetric_difference_update({("orientation", d), key})
            rhs ^= sign
            witnesses.append([b, j, list(cells[baseline:j + 2])])
        receipt.append(witnesses)
    assert not lhs and rhs == 1
    return receipt


def replay(traces, column, orientations, targets, kind, amount, common):
    for body, trace in enumerate(traces):
        ds = [d for d, _ in trace]
        state = targets["start", 0 if common else body]
        for j, (d, expected) in enumerate(trace):
            sign = state ^ orientations[column[d]]
            assert sign == expected
            if j + 1 < len(trace):
                state = targets["step", update_index(ds, j, kind, amount), sign]


def solve(traces, bodies, chart, kind, amount, common):
    groups, seen = observations(traces, kind, amount, common)
    column = {d: i for i, d in enumerate(seen)}
    masks, values, evidence = {}, {}, {}
    for key, entries in groups.items():
        first = entries[0]
        for other in entries[1:]:
            row = len(evidence)
            evidence[row] = key, first, other
            masks[row] = (1 << column[first[2]]) ^ (1 << column[other[2]])
            values[row] = first[3] ^ other[3]
    reduced = BinarySystem(masks, values, len(seen))
    feasible, rank, potentials = direct_graph(groups, seen)
    assert (rank, feasible) == (len(groups) + reduced.rank, reduced.feasible)
    proof = None
    if feasible:
        independent = [potentials["orientation", d] for d in seen]
        replay(traces, column, independent, potentials, kind, amount, common)
        vector = reduced.witness()
        orientations = [(vector >> i) & 1 for i in range(len(seen))]
        targets = {key: first[3] ^ orientations[column[first[2]]] for key, (first, *_) in groups.items()}
        replay(traces, column, orientations, targets, kind, amount, common)
    else:
        proof = verify_proof([evidence[i] for i in reduced.contradiction], bodies, chart, kind, amount, common)
    return {"groups": len(groups), "rank": reduced.rank, "constraints": len(masks),
            "feasible": feasible, "proof": proof}


def plant(chart, seed, kind, amount, common):
    rng = random.Random(seed)
    half = len(chart) // 2
    orientations = [rng.randrange(2) for _ in range(half + 1)]
    update = {}
    shared = rng.randrange(2)
    result = []
    for length in LENGTHS:
        ds = [rng.randint(1, half) for _ in range(length - 1)]
        state = shared if common else rng.randrange(2)
        where = chart.index(66)
        cells = [66]
        for j, d in enumerate(ds):
            sign = orientations[d] ^ state
            where = (where + (-d if sign else d)) % len(chart)
            cells.append(chart[where])
            key = update_index(ds, j, kind, amount), state
            if key not in update:
                update[key] = rng.randrange(2)
            state = update[key]
        result.append(cells)
    return result


def controls():
    output = []
    for case in range(16):
        kind, amounts = ("history", (1, 2, 3, 4)) if case < 8 else ("clock", (2, 3, 7, 17))
        amount = amounts[case % 4]
        label, chart = list(charts().items())[case % len(charts())]
        common = case % 2 == 0
        seed = int.from_bytes(hashlib.sha256(f"W165/causal/{case}".encode()).digest(), "big")
        bodies = plant(chart, seed, kind, amount, common)
        result = solve(unpack_ranks(bodies, chart), bodies, chart, kind, amount, common)
        assert result["feasible"]
        output.append({"case": case, "seed": seed, "chart": label, "law": kind, "amount": amount,
                       "common": common, **result})
    return output


def main():
    before = time.perf_counter()
    calibration = controls()
    bodies = from_physical_rows()
    assert bodies == read_csv()
    output = {}
    for label, chart in charts().items():
        traces = unpack_ranks(bodies, chart)
        output[label] = [
            {"law": kind, "amount": k, "common": common, **solve(traces, bodies, chart, kind, k, common)}
            for kind, k in SETTINGS
            for common in (False, True)
        ]
    result = {"controls": calibration, "eye": output, "seconds": round(time.perf_counter() - before, 6)}
    write_json(RESULTS / "causal_update.json", result)
    print(f"Causal update menu completed in {result['seconds']} s")


if __name__ == "__main__":
    main()
