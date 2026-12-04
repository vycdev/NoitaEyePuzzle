"""Standard-library replay from raw prefixes and the independent CSV frame."""

from argparse import ArgumentParser
from collections import Counter
import csv
import hashlib
from itertools import product
import json
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W237"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)


def csv_bodies():
    rows = {name: [] for name in NAMES}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for record in csv.DictReader(handle):
            row = rows[record["message"]]
            digits = record["digits_base5"]
            assert len(digits) == 3 and set(digits) <= set("01234")
            value = 25 * int(digits[0]) + 5 * int(digits[1]) + int(digits[2])
            assert value == int(record["value"]) and len(row) == int(record["index"])
            row.append(value)
    bodies = tuple(tuple(raw[1:]) for raw in rows.values())
    assert tuple(map(len, bodies)) == LENGTHS
    assert all(body[0] == 66 for body in bodies)
    assert set().union(*map(set, bodies)) == set(range(83))
    return bodies


def signature(bodies):
    return hashlib.sha256(b"\xff".join(map(bytes, bodies))).hexdigest()


def spread_at_prefixes(body, block, offset):
    """Literal projected stream, with the initial and final states included."""
    count = dict(zip(block, offset, strict=True))
    spread = max(count.values()) - min(count.values())
    for label in body:
        if label in count:
            count[label] += 1
            spread = max(spread, max(count.values()) - min(count.values()))
    return spread


def bounded_valid(body, block, lead):
    return any(spread_at_prefixes(body, block, vector) <= lead
               for vector in product(range(lead + 1), repeat=len(block))
               if min(vector) == 0)


def verify_witness(bodies, witness, n, k, e, cap, exact_cost=True):
    assert len(witness) == k
    assert sorted(a for block, _, _ in witness for a in block) == list(range(n))
    costs = []
    states = 0
    for block, lead, offsets in witness:
        assert 1 <= len(block) <= cap and lead in (1, 2)
        assert len(offsets) == len(bodies)
        for body, vector in zip(bodies, offsets, strict=True):
            assert all(type(count) is int for count in vector)
            assert min(vector) == 0 and max(vector) <= lead
            assert spread_at_prefixes(body, block, vector) <= lead
            states += 1 + len(body)
        if exact_cost and lead == 2:
            assert any(not bounded_valid(body, block, 1) for body in bodies)
        costs.append(lead == 2)
    assert sum(costs) <= e
    return {"classes": len(witness), "exceptions": sum(costs), "class_prefix_states": states}


def verify_cut(bodies, lead, certificate):
    panel, cycle, prefixes = certificate
    assert 0 <= panel < len(bodies)
    assert 2 <= len(cycle) <= 5 and len(set(cycle)) == len(cycle)
    assert len(prefixes) == len(cycle)
    body = bodies[panel]
    total = 0
    for a, b, stop in zip(cycle, [*cycle[1:], cycle[0]], prefixes, strict=True):
        assert 0 <= stop <= len(body)
        counts = Counter(body[:stop])
        total += counts[b] - counts[a]
    assert total > len(cycle) * lead
    return total - len(cycle) * lead


def verify_row(bodies, row, n=83, k=27, cap=5):
    assert row["signature"] == signature(bodies)
    witnessed = {}
    cycle_sizes = Counter()
    for threshold, records in row["nonpair_cuts"].items():
        for certificate in records:
            verify_cut(bodies, int(threshold), certificate)
            cycle_sizes[f"{threshold}/{len(certificate[1])}"] += 1
    for ceiling, decision in row["decisions"].items():
        if decision["grade"] == "SAT":
            result = verify_witness(bodies, decision["witness"], n, k, int(ceiling), cap)
            assert result["exceptions"] == decision["exceptions"]
            witnessed[ceiling] = result
    return {"checked_cycles_by_lead_and_size": dict(cycle_sizes), "witnesses": witnessed}


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("eye", "nulls"))
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    import sys
    sys.path.insert(0, str(ROOT / "scripts/work/W213"))
    from audit import shuffle_again

    eyes = csv_bodies()
    seeds = [None] if args.stage == "eye" else list(range(2373000, 2373012))
    results = []
    for seed in seeds:
        name = "eye" if seed is None else f"null_{seed}"
        row = json.loads((OUT / f"{name}.json").read_text())
        bodies, attempts = (eyes, []) if seed is None else shuffle_again(eyes, seed, cutoff=24, bins=3)
        assert attempts == row["attempts"]
        results.append({"seed": seed, **verify_row(bodies, row)})
    receipt = {"utc": args.utc, "rows": results, "cpu_seconds": time.process_time() - start}
    with (OUT / f"replay_{args.stage}.json").open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(args.stage, receipt["cpu_seconds"], len(results), flush=True)


if __name__ == "__main__":
    main()
