"""Follow-up I. Certify one-bit controllers with fixed distance lookahead."""

import hashlib
import itertools
import random
import time
from collections import defaultdict

from parity_replay import directed_jump, from_physical_rows
from run import relabel
from wheel import LENGTHS, NAMES, RESULTS, TRAIN, charts, read_csv, unpack_ranks, write_json


WINDOWS = tuple(itertools.product(range(5), range(1, 6)))
SUPPLIED = ((0, 1), (2, 1), (0, 3))


def context(distances, j, p, f):
    return tuple(distances[i] if 0 <= i < len(distances) else 0 for i in range(j - p, j + f + 1))


def groups_by_context(traces, p, f):
    groups = defaultdict(list)
    for b, trace in enumerate(traces):
        magnitudes = [d for d, _ in trace]
        for j in range(len(trace) - 1):
            key = context(magnitudes, j, p, f), trace[j][1]
            groups[key].append((b, j, trace[j + 1][1]))
    return groups


def independent_profile(traces, p, f):
    rows = []
    for trace in traces:
        distances, signs = zip(*trace)
        padded = (0,) * p + distances + (0,) * f
        for j, (previous, following) in enumerate(zip(signs, signs[1:])):
            window = padded[j:j + p + f + 1]
            rows.append((window, previous, following))
    groups = repeated = conflicting = 0
    for _, values in itertools.groupby(sorted(rows), lambda entry: entry[:2]):
        signs = [record[-1] for record in values]
        groups += 1
        repeated += len(signs) > 1
        conflicting += min(signs) != max(signs)
    return groups, repeated, conflicting


def agree_at_starts(traces):
    first_sign = {}
    for body, trace in enumerate(traces):
        d, sign = trace[0]
        if first_sign.setdefault(d, (sign, body))[0] != sign:
            return False, [first_sign[d][1], body]
    return True, None


def verify_physical(traces, bodies, chart, p, f, key, sites):
    checked = []
    for b, j, next_sign in sites:
        cells = bodies[b]
        decoded = []
        for pos in range(j - p, j + f + 1):
            if 0 <= pos < len(cells) - 1:
                d, _ = directed_jump(chart, cells[pos], cells[pos + 1])
                decoded.append(d)
            else:
                decoded.append(0)
        _, current = directed_jump(chart, cells[j], cells[j + 1])
        _, observed_next = directed_jump(chart, cells[j + 1], cells[j + 2])
        assert (tuple(decoded), current) == key and observed_next == next_sign == traces[b][j + 1][1]
        checked.append([b, j, list(cells[max(0, j - p):j + f + 2]), observed_next])
    assert checked[0][-1] != checked[1][-1]
    return checked


def field(traces, p, f, bodies=None, chart=None, full_check=True):
    groups = groups_by_context(traces, p, f)
    conflicts = []
    repeated = 0
    for key, events in groups.items():
        repeated += len(events) > 1
        first = events[0]
        other = next((site for site in events if site[-1] != first[-1]), None)
        if other is not None:
            conflicts.append((key, first, other))
    possible = not conflicts
    anchors, start_proof = agree_at_starts(traces)
    if full_check:
        assert independent_profile(traces, p, f) == (len(groups), repeated, len(conflicts))
    proof = None
    if conflicts:
        key, first, other = conflicts[0]
        proof = ({"condition": key, "sites": verify_physical(traces, bodies, chart, p, f, key, (first, other))}
                 if bodies is not None else None)
    if possible and full_check:
        updates = {key: items[0][-1] for key, items in groups.items()}
        for common in (False, True):
            if common and not anchors:
                continue
            orientation = {trace[0][0]: trace[0][1] for trace in traces} if common else {}
            for trace in traces:
                distances = [d for d, _ in trace]
                bit = 0 if common else trace[0][1]
                for j, (d, expected) in enumerate(trace):
                    sign = bit ^ orientation.get(d, 0)
                    assert sign == expected
                    if j + 1 < len(trace):
                        observed_next = updates[context(distances, j, p, f), sign]
                        bit = observed_next ^ orientation.get(distances[j + 1], 0)
    return {"groups": len(groups), "repeated": repeated, "contradictory": len(conflicts),
            "free": possible, "common": possible and anchors, "common_start_conflict": start_proof,
            "first_proof": proof}


def literal(traces, size, common):
    half = size // 2
    for orientation in itertools.product((0, 1), repeat=half):
        for starts in itertools.product((0, 1), repeat=1 if common else len(traces)):
            anchors = [starts[0 if common else b] for b in range(len(traces))]
            if any(orientation[trace[0][0] - 1] ^ bit != trace[0][1] for trace, bit in zip(traces, anchors)):
                continue
            for update in itertools.product((0, 1), repeat=2 * half * half):
                legal = True
                for bit, trace in zip(anchors, traces):
                    for j, (d, sign) in enumerate(trace):
                        if (orientation[d - 1] ^ bit) != sign:
                            legal = False
                            break
                        if j + 1 < len(trace):
                            next_d = trace[j + 1][0]
                            bit = update[2 * ((d - 1) * half + (next_d - 1)) + bit]
                    if not legal:
                        break
                if legal:
                    return True
    return False


def tiny():
    report = {}
    for size in (3, 5):
        h = size // 2
        paths = tuple(itertools.product(itertools.product(range(1, h + 1), (0, 1)), repeat=2))
        counts = defaultdict(int)
        for packet in itertools.product(paths, repeat=2):
            take = field(packet, 0, 1)
            for mode in ("common", "free"):
                assert take[mode] == literal(packet, size, mode == "common")
                counts[mode] += take[mode]
            counts["packets"] += 1
        report[size] = dict(counts)
    return report


def plant(chart, seed, p, f, common):
    rng = random.Random(seed)
    half = len(chart) // 2
    orientation = [rng.randrange(2) for _ in range(half + 1)]
    transitions = {}
    initial = rng.randrange(2)
    bodies = []
    for length in LENGTHS:
        bit = initial if common else rng.randrange(2)
        where = chart.index(66)
        distances = [rng.randint(1, half) for _ in range(length - 1)]
        cells = [66]
        for j, d in enumerate(distances):
            sign = orientation[d] ^ bit
            where = (where + (-d if sign else d)) % len(chart)
            cells.append(chart[where])
            key = context(distances, j, p, f), bit
            if key not in transitions:
                transitions[key] = rng.randrange(2)
            bit = transitions[key]
        bodies.append(cells)
    return bodies, rng.getrandbits(64)


def controls():
    output = []
    for case in range(12):
        label, chart = list(charts().items())[case % len(charts())]
        p, f = SUPPLIED[case // 4]
        common = case % 2 == 0
        seed = int.from_bytes(hashlib.sha256(f"W165/context/{case}".encode()).digest(), "big")
        bodies, new_seed = plant(chart, seed, p, f, common)
        positive = field(unpack_ranks(bodies, chart), p, f, bodies, chart)
        assert positive["common" if common else "free"]
        randomized, _ = relabel(chart, bodies, new_seed)
        contrast = {}
        for name, fixed in charts().items():
            traces = unpack_ranks(randomized, fixed)
            contrast[name] = [
                [p, f, result["free"], result["common"], result["contradictory"]]
                for p, f in WINDOWS
                for result in [field(traces, p, f, full_check=False)]
            ]
        output.append({"case": case, "seed": seed, "relabel_seed": new_seed, "chart": label,
                       "p": p, "f": f, "common": common, "true": positive, "relabeled": contrast})
    return output


def main():
    before = time.perf_counter()
    oracle = tiny()
    calibration = controls()
    bodies = from_physical_rows()
    assert bodies == read_csv()
    output = {}
    for name, chart in charts().items():
        traces = unpack_ranks(bodies, chart)
        scopes = {}
        for label, selection in (("training", slice(None, TRAIN)), ("holdout", slice(TRAIN, None)),
                                 ("all", slice(None))):
            selected = traces[selection]
            physical = bodies[selection]
            scopes[label] = [
                {"p": p, "f": f, **field(selected, p, f, physical, chart)} for p, f in WINDOWS
            ]
        output[name] = scopes
    receipt = {"tiny": oracle, "controls": calibration, "eye": output,
               "seconds": round(time.perf_counter() - before, 6)}
    write_json(RESULTS / "context_update.json", receipt)
    print(f"Context update menu completed in {receipt['seconds']} s")


if __name__ == "__main__":
    main()
