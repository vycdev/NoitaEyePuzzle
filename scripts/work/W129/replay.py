"""Independent direct pair counts, loss reconstruction and physical replay."""

from collections import Counter, defaultdict
import csv
from fractions import Fraction
from itertools import combinations, product
import json
import math
import re
from pathlib import Path

from phase import ATLAS, LABELS, LENGTHS, NAMES, PERIODS, ROOT


EXPECTED_RUNS = (
    ((24, 52), (77, 98)),
    ((24, 28), (56, 59), (86, 102)),
    ((24, 33), (61, 64), (96, 117)),
    ((24, 101),),
    ((24, 62), (90, 136)),
    ((24, 123),),
    ((24, 56), (107, 118)),
    ((24, 33), (66, 67), (110, 119)),
    ((24, 32), (100, 113)),
)


def physical_mask_audit(runs, physical=None):
    seen = [{*range(1, 25)} for _ in NAMES]
    endpoints = 0
    passage_table = ATLAS.read_text().split("## Passage table")[1].split("## Context termination table")[0]
    for line in passage_table.splitlines():
        if not re.match(r"\| P\d\d \|", line):
            continue
        parts = line.split("|")
        for endpoint in parts[2].split("/"):
            body, lo, hi = re.findall(r"[EW]\d|\d+", endpoint)
            index = NAMES.index(body)
            physical_indices = list(range(int(lo) + 1, int(hi) + 1))
            assert len(physical_indices) == int(parts[4])
            assert all(25 <= p <= LENGTHS[index] for p in physical_indices)
            if physical is not None:
                for p in physical_indices:
                    assert len(physical[index][p]) == 3
            seen[index].update(physical_indices)
            endpoints += 1
    assert runs == EXPECTED_RUNS and endpoints == 36
    train, early, late = set(), set(), set()
    for i, body in enumerate(runs):
        eligible = {t + 1 for lo, hi in body for t in range(lo, hi)}
        assert eligible | seen[i] == set(range(1, LENGTHS[i] + 1))
        assert eligible.isdisjoint(seen[i])
        for p in eligible:
            target = train if i < 6 else early if p <= 46 else late
            coords = physical[i][p] if physical is not None else (p,)
            target.update((i, coord) for coord in coords)
    assert train.isdisjoint(early | late) and early.isdisjoint(late)
    return {"atlas_endpoints": endpoints, "masked_positions": [len(s) for s in seen],
            "disjoint_physical_keys": [len(train), len(early), len(late)],
            "key_unit": "orientation eye" if physical is not None else "trigram index"}


def triangle_records(rows):
    """Rebuild the orthodox read from paired rows and independently check cell use."""
    records, used = [], set()
    assert len(rows) % 2 == 0
    for row in range(0, len(rows), 2):
        top, bottom = rows[row:row + 2]
        for start in range(0, max(len(top), len(bottom)), 3):
            up = [(row, start), (row, start + 1), (row + 1, start)]
            down = [(row + 1, start + 2), (row + 1, start + 1), (row, start + 2)]
            for kind, coords in (("up", up), ("down", down)):
                present = [(r, c) for r, c in coords if c < len(rows[r])]
                if not present:
                    continue
                assert present == coords and used.isdisjoint(coords)
                used.update(coords)
                digits = "".join(str(rows[r][c]) for r, c in coords)
                assert len(digits) == 3
                records.append((len(records), row // 2, kind, digits, int(digits, 5), coords))
    assert used == {(r, c) for r, line in enumerate(rows) for c in range(len(line))}
    return records


def eye_packet(runs, json_path=None, csv_path=None, expected_body_open=66):
    json_path = json_path or ROOT / "data/derived/messages.json"
    csv_path = csv_path or ROOT / "data/derived/trigrams.csv"
    messages = json.loads(Path(json_path).read_text())["messages"]
    indexed = defaultdict(list)
    with Path(csv_path).open(newline="") as stream:
        for cell in csv.DictReader(stream):
            indexed[cell["message"]].append((int(cell["index"]), int(cell["row_pair"]), cell["type"],
                                             cell["digits_base5"], int(cell["value"])))
    packet, physical = [], []
    aliases = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
    assert set(messages) == set(indexed) == set(aliases)
    for i, key in enumerate(aliases):
        message = messages[key]
        assert message["engine_id"] == i
        records = triangle_records(message["rows"])
        assert len(records) == len(indexed[key]) == len(message["trigrams"]) == LENGTHS[i] + 1
        assert [x[:5] for x in records] == indexed[key]
        for (index, row_pair, kind, digits, value, coords), trigram in zip(records, message["trigrams"]):
            assert (index, row_pair, kind, digits, value) == (
                trigram["index"], trigram["row_pair"], trigram["type"],
                "".join(map(str, trigram["digits"])), trigram["value"],
            )
            assert [list(c) for c in coords] == trigram["coordinates"]
        values = tuple(record[4] for record in records)
        assert values == tuple(message["values"])
        assert values[0] != values[1] and (expected_body_open is None or values[1] == expected_body_open)
        packet.append(values[1:])
        physical.append([record[5] for record in records])
    assert set(g for body in packet for g in body) == set(range(LABELS))
    assert all(all(body[i] != body[i+1] for i in range(len(body)-1)) for body in packet)
    return tuple(packet), physical_mask_audit(runs, physical)


def indicator_counts(packet, cells, indices, menu, floor=1, region=None):
    """Direct pair loop. The congruence uses signed physical indices."""
    all_equal = all_total = 0
    same = {p: [0, 0] for p in menu}
    for left, right in combinations(indices, 2):
        if min(len(cells[left]), len(cells[right])) < floor:
            continue
        for t, u in product(cells[left], cells[right]):
            if region is not None and not (region(t) and region(u)):
                continue
            equal = int(packet[left][t] == packet[right][u])
            all_equal += equal
            all_total += 1
            for p in menu:
                if t % p == u % p:
                    same[p][0] += equal
                    same[p][1] += 1
    return {p: (*both, all_equal, all_total) for p, both in same.items()}


def exact_excess(components):
    x, y, a, b = components
    return Fraction(x, y) - Fraction(a, b)


def dictionary_predictions(packet, cells, p):
    phase = defaultdict(Counter)
    for i in range(6):
        for t in cells[i]:
            phase[t % p][packet[i][t]] += 1
    probs = [Fraction(phase[t % p][packet[i][t]] + 1, sum(phase[t % p].values()) + LABELS)
             for i in (6, 7, 8) for t in cells[i]]
    loss = -math.fsum(math.log(float(prob)) for prob in probs) / len(probs)
    return loss, math.prod(probs)


def audit(packet, analysis, result):
    cells = analysis.cells
    train = indicator_counts(packet, cells, range(6), PERIODS, floor=30)
    assert list(train.values()) == result["menu"]
    p = max(PERIODS, key=lambda p: (exact_excess(train[p]), -p))
    assert p == result["nomination"]
    for label, region in (("test", None), ("early", lambda t: t < 46), ("late", lambda t: t >= 46)):
        counts = indicator_counts(packet, cells, (6, 7, 8), (p,), region=region)[p]
        assert counts == result["components"][label]
        assert exact_excess(counts) == Fraction(*result["scores"][label])
    low, high, blind = (dictionary_predictions(packet, cells, q) for q in (p, 2 * p, 1))
    assert (p if low[1] >= high[1] else 2 * p) == result["fold"]["winner"]
    assert math.isclose(low[0], result["fold"]["losses"][0], abs_tol=1e-12)
    assert math.isclose(high[0], result["fold"]["losses"][1], abs_tol=1e-12)
    assert math.isclose(blind[0], result["phase_blind_loss"], abs_tol=1e-12)
    return {"nomination_counts": len(PERIODS), "test_counts": 3, "predictive_losses": 3}


def null_replay(source, transformed, runs, arm):
    transformed_sites = [set(t for lo, hi in body for t in range(lo, hi)) for body in runs]
    for previous, candidate, segments, sites in zip(source, transformed, runs, transformed_sites):
        assert all(previous[t] == candidate[t] for t in range(len(previous)) if t not in sites)
        assert all(a != b for a, b in zip(candidate, candidate[1:]))
        for lo, hi in segments:
            ref, new = previous[lo:hi], candidate[lo:hi]
            assert sorted(ref) == sorted(new)
            if arm == "rotation":
                assert any(ref[cut:] + ref[:cut] == new for cut in range(hi - lo))
