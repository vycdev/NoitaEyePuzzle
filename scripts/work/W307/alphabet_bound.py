"""Exact off-inventory counts, marginalized over all shared primer ranks."""

import random
import sys
import time
from array import array
from collections import Counter
from itertools import combinations, product
from pathlib import Path

import replay
import trial


RAILS = ("up", "down")
LAWS = ("plaintext", "ciphertext")
FRAMES = ("arithmetic", "clear")
SIGNS = (1, -1)
CONFIGURATIONS = tuple(product(LAWS, FRAMES, SIGNS))
SUPPORTS = {
    "A": trial.PALETTE,
    "B": trial.PALETTE + "0123456789.,!?;:'\"-()/",
    "C": trial.PALETTE + "0123456789.,!?;:'\"-()/" + "abcdefghijklmno",
    "full": trial.ALPHABET,
}
INVENTORIES = {name: frozenset(trial.LETTER_RANK[letter] for letter in text) for name, text in SUPPORTS.items()}
CHECKPOINTS = {"AB": tuple(map(len, trial.PRIMERS)), "BA": tuple(map(len, trial.PRIMERS[::-1]))}
COUPLED_NULLS = 24
FIELD_BITS = 16


class PackedCounts:
    """Store the 83 per-phase shift costs together, with separate 16-bit fields."""

    def __init__(self, modulus, support):
        self.modulus = modulus
        self.width = modulus * FIELD_BITS
        self.mask = (1 << self.width) - 1
        self.ones = self.pack([1] * modulus)
        self.guard = self.ones << (FIELD_BITS - 1)
        self.invalid = {
            (u, coefficient): self.pack((u + coefficient * k) % modulus not in support for k in range(modulus))
            for u, coefficient in product(range(modulus), (1, 0, -1))
        }
        self.allowed_plus = self.pack(k in support for k in range(modulus))
        self.allowed_minus = self.pack((-k) % modulus in support for k in range(modulus))
        self.support = support

    @staticmethod
    def pack(values):
        return sum(int(value) << (FIELD_BITS * i) for i, value in enumerate(values))

    def threshold_feasible(self, packed, threshold):
        # The guard bit prevents borrows across fields. A cleared guard is a feasible cost.
        assert 0 < threshold < 1 << (FIELD_BITS - 1)
        return (((packed | self.guard) - threshold * self.ones) & self.guard) != self.guard

    def minimum(self, packed):
        if self.threshold_feasible(packed, 1):
            return 0
        values = array("H")
        values.frombytes(packed.to_bytes(self.modulus * 2, byteorder="little"))
        if sys.byteorder != "little":
            values.byteswap()
        return min(values)

    def allowed_rotated(self, u, coefficient):
        if coefficient == 0:
            return self.ones if u in self.support else 0
        base = self.allowed_plus if coefficient == 1 else self.allowed_minus
        offset = ((-coefficient * u) % self.modulus) * FIELD_BITS
        return ((base << offset) | (base >> (self.width - offset))) & self.mask


PACKERS = {name: PackedCounts(83, support) for name, support in INVENTORIES.items()}


def chronological_phases(stream, lag, law, sign, packed):
    costs = [0] * lag
    earlier = []
    for t, c in enumerate(stream):
        phase = t % lag
        if law == "ciphertext":
            u = c if t < lag else c - sign * stream[t - lag]
            coefficient = -sign if t < lag else 0
        else:
            u = c if t < lag else c - sign * earlier[t - lag]
            earlier.append(u % packed.modulus)
            coefficient = (-sign) ** (t // lag + 1)
        costs[phase] += packed.invalid[(u % packed.modulus, coefficient)]
    return costs


def replay_phases(stream, lag, law, sign, packed):
    costs = []
    for phase in range(lag):
        path = stream[phase::lag]
        if law == "ciphertext":
            shapes = [(path[0], -sign)] if path else []
            shapes.extend(((b - sign * a) % packed.modulus, 0) for a, b in zip(path, path[1:]))
        else:
            shapes = [
                (sum(c * (-sign) ** (j - i) for i, c in enumerate(path[:j + 1])) % packed.modulus,
                 (-sign) ** (j + 1))
                for j in range(len(path))
            ]
        counts = Counter(shapes)
        allowed = sum(n * packed.allowed_rotated(u, coefficient) for (u, coefficient), n in counts.items())
        costs.append(packed.ones * len(shapes) - allowed)
    return costs


def bound(streams, lag, law, sign, packed, replay_streams=None):
    table = [chronological_phases(stream, lag, law, sign, packed) for stream in streams]
    if replay_streams is None:
        replay_streams = streams
    separate = [replay_phases(stream, lag, law, sign, packed) for stream in replay_streams]
    assert table == separate
    return table


def direct_decrypt(stream, primer, law, sign, modulus):
    """Complete-primer decoding used exclusively for tiny synthetic checks."""
    plain = []
    source = stream if law == "ciphertext" else plain
    length = len(primer)
    for t, c in enumerate(stream):
        tap = primer[t] if t < length else source[t - length]
        plain.append((c - sign * tap) % modulus)
    return plain


def small_controls():
    rng = random.Random(trial.MASTER_SEED)
    cases = 0
    for modulus, law, sign, lag in product((3, 5, 7), LAWS, SIGNS, (1, 2, 3)):
        streams = [[rng.randrange(modulus) for _ in range(length)] for length in (4, 6, 8)]
        for support in ({0}, {0, 1, modulus - 1}, set(range(modulus))):
            packed = PackedCounts(modulus, support)
            table = bound(streams, lag, law, sign, packed)
            for indices in (*combinations(range(3), 2), (0, 1, 2)):
                observed = sum(packed.minimum(sum(values)) for values in zip(*(table[i] for i in indices)))
                expected = min(
                    sum(p not in support for i in indices for p in direct_decrypt(streams[i], primer, law, sign, modulus))
                    for primer in product(range(modulus), repeat=lag)
                )
                assert observed == expected
                cases += 1
    impossible = [[rank] for rank in range(83)]
    incompatible = 0
    for law, sign in product(LAWS, SIGNS):
        for name, packed in PACKERS.items():
            table = bound(impossible, 1, law, sign, packed)
            assert packed.minimum(sum(row[0] for row in table)) == 83 - len(INVENTORIES[name])
            incompatible += 1
    return {"exhaustive_tiny_scope_checks": cases, "one_phase_all_ranks_checks": incompatible}


def positive_controls(panels):
    rng = random.Random(trial.MASTER_SEED)
    info = []
    for law, frame, sign in CONFIGURATIONS:
        start = 2 if frame == "clear" else 1
        for lags, support_name in ((CHECKPOINTS["AB"], "A"), (CHECKPOINTS["BA"], "A"), ((11, 17), "C")):
            seeds = {rail: [rng.randrange(83) for _ in range(lag)] for rail, lag in zip(RAILS, lags)}
            cases = {rail: [] for rail in RAILS}
            choices = sorted(INVENTORIES[support_name])
            for panel in panels.values():
                c, p = {rail: [] for rail in RAILS}, {rail: [] for rail in RAILS}
                previous = rng.randrange(83) if frame == "arithmetic" else 66
                for rail in panel.rails[start:]:
                    seed = seeds[rail]
                    t, lag = len(p[rail]), len(seed)
                    history = c[rail] if law == "ciphertext" else p[rail]
                    tap = seed[t] if t < lag else history[t - lag]
                    plain = rng.choice([rank for rank in choices if (rank + sign * tap) % 83 != previous])
                    previous = (plain + sign * tap) % 83
                    c[rail].append(previous)
                    p[rail].append(plain)
                for rail in RAILS:
                    assert len(c[rail]) > len(seeds[rail])
                    assert direct_decrypt(c[rail], seeds[rail], law, sign, 83) == p[rail]
                    cases[rail].append(c[rail])
            packed = PACKERS[support_name]
            for rail, lag in zip(RAILS, lags):
                checked = bound(cases[rail], lag, law, sign, packed)
                assert all(packed.threshold_feasible(sum(costs), 1) for costs in zip(*checked))
            info.append({"law": law, "frame": frame, "sign": sign, "lags": lags, "support": support_name})
    return info


def rail_streams(panels, chart, frame):
    start = 2 if frame == "clear" else 1
    primary, secondary = {rail: [] for rail in RAILS}, {rail: [] for rail in RAILS}
    for panel in panels.values():
        physical = replay.physical_triangles(panel.rows)
        for rail in RAILS:
            primary[rail].append([chart.index(glyph) for glyph, label in zip(panel.values[start:], panel.rails[start:])
                                  if label == rail])
            secondary[rail].append([chart.index(triangle.value) for triangle in physical[start:] if triangle.rail == rail])
    assert primary == secondary
    return primary, secondary


def score_rail(primary, secondary, lag, law, sign, packed, pairs):
    costs = bound(primary, lag, law, sign, packed, secondary)
    minima = packed.minimum
    singles = [sum(map(minima, row)) for row in costs]
    pair_costs = [sum(minima(a + b) for a, b in zip(costs[i], costs[j])) for i, j in pairs]
    whole = sum(minima(sum(group)) for group in zip(*costs))
    witness = next((phase for phase, group in enumerate(zip(*costs)) if not packed.threshold_feasible(sum(group), 1)), None)
    return {"singles": singles, "pairs": pair_costs, "whole": whole, "first_impossible_whole_phase": witness}


def pair_summary(up, down, rail_lengths, pairs):
    total_pairs = len(up) * len(down) * len(pairs)
    min_whole = min(u["whole"] for u in up) + min(d["whole"] for d in down)
    whole_survivors = sum(u["whole"] == 0 for u in up) * sum(d["whole"] == 0 for d in down)
    best_pair = min(min(u["pairs"][p] for u in up) + min(d["pairs"][p] for d in down) for p in range(len(pairs)))
    pair_survivors = sum(sum(u["pairs"][p] == 0 for u in up) * sum(d["pairs"][p] == 0 for d in down)
                         for p in range(len(pairs)))
    active_pairs, active_survivors = 0, 0
    best_active = None
    u_lengths, d_lengths = rail_lengths
    for u_index, u in enumerate(up, 1):
        for d_index, d in enumerate(down, 1):
            active = [a > u_index and b > d_index for a, b in zip(u_lengths, d_lengths)]
            if sum(active) < 3:
                continue
            for p, (i, j) in enumerate(pairs):
                if active[i] and active[j]:
                    active_pairs += 1
                    cost = u["pairs"][p] + d["pairs"][p]
                    active_survivors += cost == 0
                    if best_active is None or cost < best_active:
                        best_active = cost
    return {"length_pairs": len(up) * len(down), "minimum_nine_panel_cost": min_whole,
            "nine_panel_survivors": whole_survivors, "panel_pair_length_cases": total_pairs,
            "minimum_panel_pair_cost": best_pair, "panel_pair_length_survivors": pair_survivors,
            "active_panel_pair_length_cases": active_pairs, "minimum_active_panel_pair_cost": best_active,
            "active_panel_pair_length_survivors": active_survivors}


def fixed(up, down):
    return {"whole": up["whole"] + down["whole"],
            "singles": [a + b for a, b in zip(up["singles"], down["singles"])],
            "pairs": [a + b for a, b in zip(up["pairs"], down["pairs"])],
            "first_impossible_whole_phase_by_rail": [up["first_impossible_whole_phase"], down["first_impossible_whole_phase"]]}


def scan(panels, chart, all_lengths):
    pairs = list(combinations(range(len(panels)), 2))
    result = {}
    for law, frame, sign in CONFIGURATIONS:
        primary, secondary = rail_streams(panels, chart, frame)
        lengths = [list(map(len, primary[rail])) for rail in RAILS]
        key = f"{law}/{frame}/{sign:+d}"
        result[key] = {}
        for name, packed in PACKERS.items():
            tables = {}
            for rail, widths in zip(RAILS, lengths):
                lags = range(1, max(widths) + 1) if all_lengths else sorted(set(CHECKPOINTS["AB"]))
                tables[rail] = {lag: score_rail(primary[rail], secondary[rail], lag, law, sign, packed, pairs) for lag in lags}
            u, d = (tables[rail] for rail in RAILS)
            row = {tag: fixed(u[lag_up], d[lag_down]) for tag, (lag_up, lag_down) in CHECKPOINTS.items()}
            if all_lengths:
                row["length_menu"] = pair_summary(list(u.values()), list(d.values()), lengths, pairs)
            if name == "full":
                assert all(a["whole"] == 0 and not any(a["pairs"]) and not any(a["singles"])
                           for table in (u, d) for a in table.values())
            result[key][name] = row
    return result


def equality_pattern(values):
    order = {}
    return tuple(order.setdefault(value, len(order)) for value in values)


def coupled_null(panels, seed):
    rng = random.Random(seed)
    # Use raw positions [25, shortest_len), equivalent to body positions [24, shortest_len-1).
    pool = {rail: [] for rail in RAILS}
    for pos in range(trial.PREFIX + 1, min(len(panel.values) for panel in panels.values())):
        labels = {panel.rails[pos] for panel in panels.values()}
        if len(labels) == 1:
            pool[labels.pop()].append(pos)
    original = [panel.values for panel in panels.values()]
    for attempt in range(1, 10001):
        order = list(range(min(map(len, original))))
        for cells in pool.values():
            permuted = cells.copy()
            rng.shuffle(permuted)
            for target, source in zip(cells, permuted):
                order[target] = source
        candidate = [[values[i] for i in order] + values[len(order):] for values in original]
        if all(trial.no_doubles(row) for row in candidate):
            break
    else:
        return None, {"seed": seed, "attempts": 10000, "status": "capped"}
    constrained = {pos for cells in pool.values() for pos in cells}
    assert Counter(equality_pattern(row[pos] for row in original) for pos in constrained) == Counter(
        equality_pattern(row[pos] for row in candidate) for pos in constrained
    )
    for rail, cells in pool.items():
        assert Counter(tuple(row[pos] for row in original) for pos in cells) == Counter(
            tuple(row[pos] for row in candidate) for pos in cells
        ), rail
    packet = {}
    for (name, panel), values in zip(panels.items(), candidate):
        assert all(glyph == other for pos, (glyph, other) in enumerate(zip(values, panel.values)) if pos not in constrained)
        assert trial.histograms(values, panel.rails) == trial.histograms(panel.values, panel.rails)
        rows = replay.render(values, panel.triangles, panel.widths)
        triangles = replay.physical_triangles(rows)
        packet[name] = trial.Panel(values, panel.rails, triangles, rows)
    return packet, {"seed": seed, "attempts": attempt, "status": "complete", "mutable_columns": list(map(len, pool.values())),
                    "changed_cells": sum(a != b for old, new in zip(original, candidate) for a, b in zip(old, new))}


def condensed_null(score):
    return {key: {support: {tag: {"whole": row["whole"], "lowest_pair": min(row["pairs"]),
                                 "zero_pairs": row["pairs"].count(0)} for tag, row in assignments.items()}
                  for support, assignments in inventories.items()}
            for key, inventories in score.items()}


def main():
    start = time.perf_counter()
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 2 —", 1)[1].split("\n### Follow-up", 1)[0].strip()
    tiny = small_controls()
    eyes = trial.read_eye()
    chart = sorted({glyph for panel in eyes.values() for glyph in panel.values[1:]})
    assert len(chart) == 83
    plants = positive_controls(eyes)
    eye_scores = scan(eyes, chart, all_lengths=True)
    master = random.Random(trial.MASTER_SEED)
    nulls = []
    for packet_id in range(1, COUPLED_NULLS + 1):
        packet, info = coupled_null(eyes, master.getrandbits(64))
        if packet is not None:
            info["scores"] = condensed_null(scan(packet, chart, all_lengths=False))
        nulls.append({"id": packet_id, **info})
    path = trial.RESULTS / "alphabet_bound.json"
    receipt = {"command": "python3 -B scripts/work/W307/alphabet_bound.py",
               "protocol_sha256": trial.sha256(protocol.encode()), "chart": chart,
               "inputs": [trial.pin(p) for p in (trial.CSV_PATH, trial.JSON_PATH)],
               "code": [trial.pin(p) for p in (Path(__file__).resolve(), trial.SCRIPT, trial.SCRIPT.with_name("replay.py"))],
               "support": SUPPORTS, "checkpoints": CHECKPOINTS, "panel_order": list(eyes),
               "pairs": list(combinations(eyes, 2)), "small_controls": tiny, "positive_controls": plants,
               "eye_scores": eye_scores, "coupled_nulls": nulls, "elapsed_seconds": time.perf_counter() - start}
    trial.write_json(path, receipt, indent=2)
    print(f"{path.relative_to(trial.ROOT)}: {len(eye_scores)} configurations, "
          f"{sum(row['status'] == 'complete' for row in nulls)} complete coupled nulls, "
          f"{receipt['elapsed_seconds']:.2f} seconds")


if __name__ == "__main__":
    main()
