"""Conditional shared-clock score for the six frozen placement/sign choices."""

import json
import random
from itertools import accumulate, combinations, groupby, product
from time import perf_counter

import copies
import trial

TRIPLES = (("east1", "west1", "east2"), ("east4", "west4", "east5"))
SETTINGS = tuple(product(trial.MODES, trial.SIGNS))
SEED = 2026120319804
START = 25
REPLICATES = 399
RECEIPT = trial.ROOT / "results/work/W198/rejoins.json"


def pair_checks(maps, native, a, b, sign, texts=None):
    compared = []
    for index in range(START, min(len(maps[a]), len(maps[b]))):
        left, right = maps[a][index], maps[b][index]
        if left is None or right is None:
            continue
        equal = copies.discrepancy(left, right, sign) == 0
        if texts is not None:
            assert equal == (texts[a]["text"][left.payload_index] == texts[b]["text"][right.payload_index])
        compared.append((index, (native[a][index], native[b][index]), equal))
    return compared


def longest_crossing(compared, audit=False):
    active_start = None
    best = (0, None)
    for i, (clock, geometry, equal) in enumerate(compared):
        if equal and active_start is None:
            active_start = i
        if not equal:
            active_start = None
        if active_start is not None and compared[active_start][1] != geometry:
            span = (i - active_start + 1, [compared[active_start][0], clock + 1])
            if span[0] > best[0]:
                best = span
    if audit:
        structural = []
        for equal, entries in groupby(compared, key=lambda row: row[2]):
            run = list(entries)
            if equal and len({row[1] for row in run}) > 1:
                structural.append((len(run), [run[0][0], run[-1][0] + 1]))
        assert best == max(structural, key=lambda row: row[0], default=(0, None))
    return best


def pair_rows(panels):
    return {name: tuple(pair for pair, row in enumerate(trial.body_rows(raw)) for _ in row) for name, raw in panels.items()}


def score(panels, candidates=None, audit=False):
    native = pair_rows(panels)
    records = {}
    for mode in trial.MODES:
        mapped = copies.cells_by_body(panels, mode)
        for sign in trial.SIGNS:
            comparisons = []
            total = matches = 0
            lengths = []
            texts = None if candidates is None else candidates[f"{trial.KEYWORDS[0]}/{sign:+d}/{mode}"]["panels"]
            for triple in TRIPLES:
                triple_results = []
                for a, b in combinations(triple, 2):
                    compared = pair_checks(mapped, native, a, b, sign, texts)
                    best, bounds = longest_crossing(compared, audit)
                    matched = sum(row[2] for row in compared)
                    triple_results.append(best)
                    matches += matched
                    total += len(compared)
                    comparisons.append({"a": a, "b": b, "matched": matched, "compared": len(compared),
                                        "best_crossing": best, "interval": bounds})
                lengths.append(max(triple_results))
            records[f"{mode}/{sign:+d}"] = {"score": (min(lengths), matches), "best_by_triple": lengths,
                                           "denominator": total, "pairs": comparisons}
    return records


def column_anchors(panels):
    starts = set(range(trial.PREFIX))
    for raw in panels.values():
        boundaries = (0,) + tuple(accumulate(map(len, trial.body_rows(raw))))[:-1]
        starts.update(pos + offset for pos in boundaries for offset in range(2))
    return starts


def shuffle_columns(original, rng):
    parent = {name: trial.flatten(trial.body_rows(raw)) for name, raw in original.items()}
    output = {name: [] for name in parent}
    pinned = column_anchors(original)
    worst = 0
    for clock in range(max(map(len, parent.values()))):
        visible = {name: values[clock] for name, values in parent.items() if clock < len(values)}
        if clock in pinned:
            assignment = {value: value for value in visible.values()}
        else:
            classes = tuple(dict.fromkeys(visible.values()))
            for attempt in range(1, 10_001):
                assignment = dict(zip(classes, rng.sample(range(83), len(classes))))
                if all(assignment[glyph] != output[name][-1]
                       and (clock + 1 not in pinned or clock + 1 >= len(parent[name])
                            or assignment[glyph] != parent[name][clock + 1]) for name, glyph in visible.items()):
                    worst = max(worst, attempt)
                    break
            else:
                raise RuntimeError("column rejection budget exceeded")
        for name, glyph in visible.items():
            output[name].append(assignment[glyph])

    result = {}
    for name, raw in original.items():
        stream = (raw[0][0],) + tuple(output[name])
        edges = (0,) + tuple(accumulate(map(len, raw)))
        result[name] = tuple(stream[left:right] for left, right in zip(edges, edges[1:]))
    return result, worst


def audit_columns(original, packet):
    pins = column_anchors(original)
    a = {name: trial.flatten(trial.body_rows(rows)) for name, rows in original.items()}
    b = {name: trial.flatten(trial.body_rows(rows)) for name, rows in packet.items()}
    for name, raw in original.items():
        assert list(map(len, raw)) == list(map(len, packet[name]))
        assert packet[name][0][0] == raw[0][0] and trial.no_doubles(trial.flatten(packet[name]))
        assert all(a[name][clock] == b[name][clock] for clock in pins if clock < len(a[name]))
    for u, v in combinations(a, 2):
        assert [x == y for x, y in zip(a[u], a[v])] == [x == y for x, y in zip(b[u], b[v])]


def control_packets(panels, master, arm):
    seen = {tuple(panels.values())}
    for _ in range(REPLICATES):
        rejected = []
        for _ in range(1_000):
            seed = master.getrandbits(64)
            rng = random.Random(seed)
            if arm == "row":
                shuffled = {name: trial.shuffled_panel(rows, True, rng) for name, rows in panels.items()}
                packet = {name: result[0] for name, result in shuffled.items()}
                worst = max(max(row[1]) for row in shuffled.values())
                if packet != panels:
                    trial.audit_shuffle(panels, packet, True)
            else:
                packet, worst = shuffle_columns(panels, rng)
                audit_columns(panels, packet)
            snapshot = tuple(packet.values())
            if snapshot in seen:
                rejected.append(seed)
                continue
            seen.add(snapshot)
            yield packet, {"seed": seed, "rejected_seeds": rejected, "maximum_local_draws": worst}
            break
        else:
            raise RuntimeError(f"{arm} packet budget exceeded")


def planted_packet(mode, sign, rng):
    # Each source copy runs from clock 47 through 57. Pair 2 begins at 51.
    widths = {name: (25, 26, 26, 6 + i) for i, name in enumerate(trial.PANELS)}
    frame = {name: i + 70 for i, name in enumerate(trial.PANELS)}
    starts = (0, 25, 51, 77)
    marker = 0 if mode == "row" else 1
    markers = {name: {start + marker: rng.randrange(83) for start in starts} for name in widths}
    for values in markers.values():
        values[marker] = 66 if mode == "row" else 5
    raw = {name: [frame[name]] for name in widths}
    for clock in range(max(map(sum, widths.values()))):
        block = max(start for start in starts if start <= clock)
        alive = [name for name, shape in widths.items() if clock < sum(shape)]
        if clock == block + marker:
            for name in alive:
                raw[name].append(markers[name][clock])
            continue
        groups = [tuple(alive)] if clock < 24 else [(name,) for name in alive]
        if 47 <= clock < 58:
            groups = list(TRIPLES) + [(name,) for name in alive if all(name not in group for group in TRIPLES)]
        for group in groups:
            forbidden = set()
            for name in group:
                rotation = sign * markers[name][block + marker]
                forbidden.add((raw[name][-1] - rotation) % 83)
                next_marker = markers[name].get(clock + 1)
                if next_marker is not None:
                    forbidden.add((next_marker - rotation) % 83)
            rank = rng.choice([rank for rank in range(83) if rank not in forbidden])
            for name in group:
                raw[name].append((rank + sign * markers[name][block + marker]) % 83)
    assert all(trial.no_doubles(tuple(row)) for row in raw.values())
    result = {}
    for name, sequence in raw.items():
        boundaries = (0,) + tuple(accumulate((widths[name][0] + 1,) + widths[name][1:]))
        result[name] = tuple(tuple(sequence[lo:hi]) for lo, hi in zip(boundaries, boundaries[1:]))
    return result


def qualification():
    rng = random.Random(SEED + 1)
    checked = 0
    for mode, sign in ((mode, sign) for mode, sign in SETTINGS if mode != "body"):
        for _ in range(4):
            packet = planted_packet(mode, sign, rng)
            mapped = copies.cells_by_body(packet, mode)
            native = pair_rows(packet)
            for group in TRIPLES:
                for a, b in combinations(group, 2):
                    planted = [row for row in pair_checks(mapped, native, a, b, sign) if 47 <= row[0] < 58]
                    assert len(planted) == 10 and longest_crossing(planted, True)[0] == 10
                    edited = [(clock, geometry, equal and clock != 50) for clock, geometry, equal in planted]
                    assert longest_crossing(edited, True)[0] == 0
            positive = score(packet, candidates=trial.test_menu(packet), audit=True)
            assert positive[f"{mode}/{sign:+d}"]["score"][0] >= 10
            assert positive["body/+1"] == positive["body/-1"]
            checked += 1
    # Literal shared ciphertext under the common body-leading indicator is unchanged by either sign.
    original = planted_packet("row", 1, rng)
    same = {name: original["east1"] for name in original}
    baseline = score(same, audit=True)
    assert baseline["body/+1"] == baseline["body/-1"]
    assert baseline["body/+1"]["score"] == (58, 348)
    return checked


def main():
    start = perf_counter()
    checked = qualification()
    panels = trial.load_csv(trial.CSV.read_bytes())
    candidates = json.loads(trial.OUTPUT.read_text(encoding="utf-8"))["eye"]
    eyes = score(panels, candidates=candidates, audit=True)
    master = random.Random(SEED)
    arms = {}
    for arm in ("row", "column"):
        arms[arm] = []
        for packet, record in control_packets(panels, master, arm):
            control = score(packet, audit=True)
            record["scores"] = {key: value["score"] for key, value in control.items()}
            if arm == "column":
                assert control["body/+1"] == eyes["body/+1"]
            record["maximum"] = max(record["scores"].values())
            arms[arm].append(record)
    for key, result in eyes.items():
        result["tail"] = {arm: (1 + sum(record["maximum"] >= result["score"] for record in controls)) / (1 + REPLICATES)
                          for arm, controls in arms.items()}
        result["passes"] = result["score"][0] >= 6 and all(p <= .05 for p in result["tail"].values())
    receipt = {"seed": SEED, "row_and_late_positives": checked, "eyes": eyes, "arms": arms,
               "seconds": perf_counter() - start}
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"seconds": receipt["seconds"], "eye": {key: value["score"] for key, value in eyes.items()}}))


if __name__ == "__main__":
    main()
