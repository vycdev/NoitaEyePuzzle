"""Follow-up M. Construct opposite late-sign witnesses in the causal history model."""

import hashlib
import itertools
import json
import random
import time

from causal_update import observations, plant, update_index
from context_forecast import LATE
from parity_replay import from_physical_rows, physical_trace
from wheel import BinarySystem, RESULTS, TRAIN, charts, read_csv, unpack_ranks


COMPLETIONS = 64


def seed_from(chart, p, case):
    key = f"W165/causal-completions/{chart}/{p}/{case}"
    return int.from_bytes(hashlib.sha256(key.encode()).digest(), "big")


def sample(system, rng):
    bits = 0
    for i in range(system.variables):
        if i not in system.basis:
            bits |= rng.getrandbits(1) << i
    for pivot, (row, sign, _) in sorted(system.basis.items()):
        assigned = bin(bits & row).count("1") % 2
        bits |= (assigned ^ sign) << pivot
    return tuple((bits >> i) & 1 for i in range(system.variables))


def make_training(traces, p, half):
    groups, _ = observations(traces[:TRAIN], "history", p, False)
    equations, known = {}, {}
    for entries in groups.values():
        reference = entries[0]
        for other in entries[1:]:
            location = len(known)
            equations[location] = (1 << (reference[2] - 1)) ^ (1 << (other[2] - 1))
            known[location] = reference[3] ^ other[3]
    system = BinarySystem(equations, known, half)
    return groups, system


def audit(traces, chart, p, label):
    groups, system = make_training(traces, p, len(chart) // 2)
    if not system.feasible:
        return None
    holdout = [tuple(distance for distance, _ in trace) for trace in traces[TRAIN:]]
    anchors = [trace[0][1] for trace in traces[TRAIN:]]
    contexts = [tuple(update_index(ds, j, "history", p) for j in range(len(ds) - 1)) for ds in holdout]
    missing = sorted({
        ("step", symbol, sign)
        for series in contexts for symbol in series for sign in (0, 1)
    } - groups.keys())
    witness = [[[-1, -1] for _ in range(len(ds) - LATE)] for ds in holdout]
    for completion in range(COMPLETIONS):
        rng = random.Random(seed_from(label, p, completion))
        orientation = sample(system, rng)
        table = {}
        for key, entries in groups.items():
            implied = {observed ^ orientation[d - 1] for _, _, d, observed in entries}
            assert len(implied) == 1
            table[key] = implied.pop()
        table.update((key, rng.getrandbits(1)) for key in missing)
        for b, (ds, windows, anchor) in enumerate(zip(holdout, contexts, anchors)):
            state = anchor ^ orientation[ds[0] - 1]
            position = chart.index(66)
            cells = [66]
            signs = []
            for j, d in enumerate(ds):
                sign = state ^ orientation[d - 1]
                signs.append(sign)
                position = (position + (-d if sign else d)) % len(chart)
                cells.append(chart[position])
                if j < len(windows):
                    state = table["step", windows[j], sign]
            assert signs[0] == anchor
            literal, = physical_trace([cells], chart)
            assert literal == tuple(zip(ds, signs))
            for j, ((_, source_sign), (d, target_sign)) in enumerate(zip(literal, literal[1:])):
                assert table["step", windows[j], source_sign] == (target_sign ^ orientation[d - 1])
            for i, sign in enumerate(signs[LATE:]):
                if witness[b][i][sign] < 0:
                    witness[b][i][sign] = completion
    return {
        "chart": label, "p": p, "rank": system.rank, "missing": len(missing),
        "positions": sum(len(body) for body in witness),
        "both": sum(-1 not in pairs for body in witness for pairs in body),
        "witness_indices": witness,
    }


def tiny():
    system = BinarySystem({0: 0b011}, {0: 1}, 3)
    direct = {bits for bits in itertools.product((0, 1), repeat=3) if (bits[0] ^ bits[1]) == 1}
    seeds = [seed_from("tiny", 1, i) for i in range(COMPLETIONS)]
    observed = {sample(system, random.Random(seed)) for seed in seeds}
    assert observed == direct
    return {"draws": COMPLETIONS, "literal": sorted(direct)}


def main():
    before = time.perf_counter()
    oracle = tiny()
    calibration = []
    for case in range(8):
        p = case % 4 + 1
        label, chart = list(charts().items())[case % len(charts())]
        seed = int.from_bytes(hashlib.sha256(f"W165/causal/{case}".encode()).digest(), "big")
        bodies = plant(chart, seed, "history", p, case % 2 == 0)
        result = audit(unpack_ranks(bodies, chart), chart, p, label)
        assert result is not None
        calibration.append({key: value for key, value in result.items() if key != "witness_indices"})
    bodies = from_physical_rows()
    assert bodies == read_csv()
    output = []
    for label, chart in charts().items():
        traces = unpack_ranks(bodies, chart)
        for p in range(1, 5):
            item = audit(traces, chart, p, label)
            if item is not None:
                output.append(item)
    result = {"oracle": oracle, "controls": calibration, "eye": output, "completions": COMPLETIONS,
              "seconds": round(time.perf_counter() - before, 6)}
    path = RESULTS / "causal_completions.json"
    path.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Causal history ambiguity witnesses checked in {result['seconds']} s")


if __name__ == "__main__":
    main()
