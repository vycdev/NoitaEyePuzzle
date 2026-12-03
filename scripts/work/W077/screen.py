"""W077 fixed single-letter corruption screen, using synthetic data only."""

from collections import Counter
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import random
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W013"))
from qualify import P, LETTERS, TRACE_ROWS, difference_audit, ordered_trace


SEED = 20261203077
CASES = 8
DOSES = (12, 24, 32)
CONSTRAINTS = ("d_to_y", "y_to_d", "z_to_d")
RECEIPTS = ROOT / "results/work/W077"


def plants(seed, count):
    rng = random.Random(seed)
    squares = {x * x % P for x in range(1, P)}
    pairs = [(a, b) for a, b in product(range(2, P), repeat=2)
             if a != b and a * b % P in squares and (a - 1) * (b - 1) % P in squares]
    assert len(pairs) == 1560
    for pair in rng.sample(pairs, count):
        a_q, a_n = pair
        shift = rng.randrange(P)
        letters = sorted(rng.sample(range(P), LETTERS))
        start = rng.randrange(P)
        sequence = rng.choices(letters, k=TRACE_ROWS)
        theta = tuple((shift + (a_q if d in squares else a_n) * d) % P for d in range(P))
        moves = {b: tuple((s + theta[(b - s) % P]) % P for s in range(P)) for b in letters}
        trace = ordered_trace(moves, start, sequence)

        translated_moves = {b: {} for b in letters}
        for d, y in enumerate(theta):
            assert y == (shift + (a_q if pow(d, (P - 1) // 2, P) == 1 else a_n) * d) % P
            for b in letters:
                translated_moves[b][(b - d) % P] = (b - (d - y)) % P
        assert all(len(set(move.values())) == P for move in translated_moves.values())
        assert len(set(theta)) == P
        state = start
        for b, row in zip(sequence, trace):
            target = translated_moves[b][state]
            assert row == (state, b, target)
            state = target
        yield {"multipliers": pair, "shift": shift, "letters": letters, "start": start}, theta, trace


def prefixes(trace, doses):
    seen = set()
    next_dose = iter(doses)
    dose = next(next_dose)
    for index, (s, b, _) in enumerate(trace):
        seen.add((b - s) % P)
        if len(seen) == dose:
            yield dose, trace[:index + 1]
            dose = next(next_dose, None)
            if dose is None:
                return
    raise ValueError(f"trace too short for dose {dose}")


def conflict_kind(left, right, p=P):
    ds, db, dt = ((b - a) % p for a, b in zip(left, right))
    same = (ds == db, ds == dt, dt == db)
    return CONSTRAINTS[same.index(True)] if sum(same) == 1 else None


def pairwise_audit(rows, p=P):
    conflicts = {name: [] for name in CONSTRAINTS}
    for (i, left), (j, right) in combinations(enumerate(rows), 2):
        kind = conflict_kind(left, right, p)
        if kind is not None:
            conflicts[kind].append((i, j))
    return conflicts


def conflict_key(kind, row, p=P):
    s, b, t = row
    return {"d_to_y": b - s, "y_to_d": t - s, "z_to_d": t - b}[kind] % p


def audit(rows):
    _, first_route = difference_audit(rows, P)
    second_route = pairwise_audit(rows)
    for kind, witnesses in second_route.items():
        report = first_route[kind]
        assert report["count"] == len({conflict_key(kind, rows[i]) for i, _ in witnesses})
        if report["first_pair"] is not None:
            pair = tuple(report["first_pair"])
            assert any(pair == (rows[i], rows[j]) for i, j in witnesses)
    return second_route


def corruption(rows, index, shift):
    s, b, t = rows[index]
    changed = rows.copy()
    changed[index] = (s, (b + shift) % P, t)
    return changed


def run():
    started = perf_counter()
    summary = {dose: Counter() for dose in DOSES}
    cases = []
    for case_number, (metadata, theta, trace) in enumerate(plants(SEED, CASES), start=1):
        chart_shift = 11 * case_number % P
        case = {**metadata, "chart_shift": chart_shift, "prefixes": {}}
        for dose, rows in prefixes(trace, DOSES):
            index = (len(rows) - 1) // 2
            corrupt = corruption(rows, index, 1)
            relabelled = [tuple((value + chart_shift) % P for value in row) for row in rows]
            assert all((s + theta[(b - s) % P]) % P == t for s, b, t in relabelled)
            arms = {"single_error": corrupt, "clean": rows, "relabelled": relabelled}
            report = {name: audit(packet) for name, packet in arms.items()}
            for name, witnesses in report.items():
                summary[dose][name] += any(witnesses.values())
            for kind, witnesses in report["single_error"].items():
                summary[dose][kind] += bool(witnesses)
                assert all(index in pair for pair in witnesses)
            case["prefixes"][dose] = {"rows": len(rows), "changed_index": index,
                                      "before": rows[index], "after": corrupt[index],
                                      "witness_indices": report}
        case["trace_sha256"] = hashlib.sha256(json.dumps(trace).encode()).hexdigest()
        cases.append(case)

    clean_rejection = any(row["clean"] or row["relabelled"] for row in summary.values())
    verdict = "UNCLEAR" if clean_rejection else ("TOOL" if summary[24]["single_error"] >= 6 else "NOTHING")
    receipt = {"seed": SEED, "field": P, "trace_rows": TRACE_ROWS, "doses": DOSES,
               "summary": summary, "cases": cases, "verdict": verdict,
               "seconds": perf_counter() - started}
    (RECEIPTS / "screen.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("summary", "verdict", "seconds")}, indent=2))


if __name__ == "__main__":
    run()
