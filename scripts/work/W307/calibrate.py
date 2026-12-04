"""Calibrate the registered ciphertext-feedback continuation maximum against two nulls."""

import argparse
import json
import random
import time
from dataclasses import dataclass
from itertools import combinations, groupby, product
from pathlib import Path

import alphabet_bound as ab
import replay
import trial


REPLICATES = 199
SUPPORT = ab.INVENTORIES["C"]
RULES = tuple(product(ab.FRAMES, ab.SIGNS))
MATCHES = {sign: [[(b - sign * a) % 83 in SUPPORT for a in range(83)] for b in range(83)] for sign in ab.SIGNS}
PREFIX_MASK = {sign: [sum(1 << (((rank - plain) * sign) % 83) for plain in SUPPORT) for rank in range(83)]
               for sign in ab.SIGNS}


@dataclass(frozen=True)
class Tail:
    first: int
    off_book: int


def longest_ones(mask):
    length = 0
    while mask:
        length += 1
        mask &= mask << 1
    return length


def wire_tracks(panels, chart):
    ranks = {glyph: i for i, glyph in enumerate(chart)}
    out = {}
    for frame in ab.FRAMES:
        start = 2 if frame == "clear" else 1
        out[frame] = [tuple([(i, ranks[glyph]) for i, (glyph, label) in enumerate(zip(panel.values[start:], panel.rails[start:]))
                             if label == rail] for rail in ab.RAILS) for panel in panels.values()]
    return out


def lag_tails(sites, valid):
    bad = [None]
    ranks = [rank for _, rank in sites]
    for lag in range(1, len(sites)):
        off_book = sum(1 << pos for (pos, rank), earlier in zip(sites[lag:], ranks) if not valid[rank][earlier])
        bad.append(Tail(sites[lag][0], off_book))
    return bad


def bit_scan(tracks, sign):
    tails = [tuple(lag_tails(rail, MATCHES[sign]) for rail in panel) for panel in tracks]
    panel_end = [sum(map(len, panel)) for panel in tracks]
    pair_count, triple_count, max_run = 0, 0, 0
    for i, j in combinations(range(len(tails)), 2):
        possible = [[lag for lag in range(1, min(len(tails[i][r]), len(tails[j][r])))
                     if not (tails[i][r][lag].off_book or tails[j][r][lag].off_book)] for r in range(2)]
        for up, down in product(*possible):
            at_least_one_third = False
            for k, (u, d) in enumerate(tails):
                if k in (i, j) or up >= len(u) or down >= len(d):
                    continue
                triple_count += 1
                at_least_one_third = True
                interval = ((1 << panel_end[k]) - 1) ^ ((1 << max(u[up].first, d[down].first)) - 1)
                max_run = max(max_run, longest_ones(interval & ~(u[up].off_book | d[down].off_book)))
            if at_least_one_third:
                for r, lag in enumerate((up, down)):
                    assert all(PREFIX_MASK[sign][a] & PREFIX_MASK[sign][b]
                               for (_, a), (_, b) in zip(tracks[i][r][:lag], tracks[j][r][:lag]))
                pair_count += 1
    return {"complete_pair_cases": pair_count, "pair_third_cases": triple_count, "longest": max_run}


def alternate_scan(panels, chart, frame, sign):
    start = 2 if frame == "clear" else 1
    physical = [replay.physical_triangles(panel.rows)[start:] for panel in panels.values()]
    marks = []
    for triangles in physical:
        rail_marks = []
        for rail in ab.RAILS:
            path = [(i, chart.index(t.value)) for i, t in enumerate(triangles) if t.rail == rail]
            for_lag = {lag: [(index, (current - sign * old) % 83 in SUPPORT)
                             for (_, old), (index, current) in zip(path, path[lag:])]
                       for lag in range(1, len(path))}
            rail_marks.append(for_lag)
        marks.append(rail_marks)
    survivors = [tuple({lag for lag, positions in rail.items() if all(good for _, good in positions)}
                       for rail in panel) for panel in marks]
    pairs, triplets, max_run = 0, 0, 0
    for i, j in combinations(range(len(marks)), 2):
        for u, d in product(survivors[i][0] & survivors[j][0], survivors[i][1] & survivors[j][1]):
            count = 0
            for k, (up, down) in enumerate(marks):
                if k == i or k == j or u not in up or d not in down:
                    continue
                count += 1
                first = max(up[u][0][0], down[d][0][0])
                good = [state for index, state in sorted(up[u] + down[d]) if index >= first]
                length = max((sum(1 for _ in run) for ok, run in groupby(good) if ok), default=0)
                max_run = max(max_run, length)
            triplets += count
            pairs += bool(count)
    return {"complete_pair_cases": pairs, "pair_third_cases": triplets, "longest": max_run}


def score(panels, chart):
    tracks = wire_tracks(panels, chart)
    shapes = {}
    for frame, sign in RULES:
        summary = bit_scan(tracks[frame], sign)
        assert summary == alternate_scan(panels, chart, frame, sign)
        shapes[f"ciphertext/{frame}/{sign:+d}"] = summary
    return {"maximum": max(r["longest"] for r in shapes.values()), "configurations": shapes}


def positive_controls(panels, chart, seed):
    rng = random.Random(seed)
    results = []
    for frame, sign in RULES:
        for lags, name in product(((11, 17), (22, 32), (32, 22)), ("A", "C")):
            support = sorted(ab.INVENTORIES[name])
            primers = {rail: [rng.randrange(83) for _ in range(lag)] for rail, lag in zip(ab.RAILS, lags)}
            start = 2 if frame == "clear" else 1
            first_rail = next(iter(panels.values())).rails[start]
            first_plain = rng.choice(support)
            primers[first_rail][0] = (chart.index(66) - first_plain) * sign % 83
            packet = {}
            for panel_name, panel in panels.items():
                wire = panel.values[:start]
                histories = {rail: [] for rail in ab.RAILS}
                for i, rail in enumerate(panel.rails[start:]):
                    primer, history = primers[rail], histories[rail]
                    t, lag = len(history), len(primer)
                    tap = primer[t] if t < lag else history[t - lag]
                    plain = first_plain if i == 0 and frame == "arithmetic" else rng.choice(
                        [p for p in support if chart[(p + sign * tap) % 83] != wire[-1]]
                    )
                    c = (plain + sign * tap) % 83
                    history.append(c)
                    wire.append(chart[c])
                assert wire[1] == 66 and trial.no_doubles(wire)
                rows = replay.render(wire, panel.triangles, panel.widths)
                triangles = replay.physical_triangles(rows)
                packet[panel_name] = trial.Panel(wire, panel.rails, triangles, rows)
            true_exposure = max(sum(map(len, path)) - max(r[lag][0] for r, lag in zip(path, lags))
                                for path in wire_tracks(packet, chart)[frame])
            outcome = score(packet, chart)
            assert outcome["configurations"][f"ciphertext/{frame}/{sign:+d}"]["longest"] >= true_exposure
            results.append({"support": name, "frame": frame, "sign": sign, "lags": lags,
                            "known_exposure": true_exposure, "score": outcome["maximum"]})
    return results


def tail_report(eye, draws):
    exceedances = sum(row["score"]["maximum"] >= eye["maximum"] for row in draws)
    return {"replicates": len(draws), "inclusive_exceedances": exceedances,
            "empirical_tail": (1 + exceedances) / (1 + len(draws)) if len(draws) == REPLICATES else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("law", choices=("per_panel", "common_column"))
    law = parser.parse_args().law
    began = time.perf_counter()
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 6 —", 1)[1].split("\n## Results\n", 1)[0].strip()
    eyes = trial.read_eye()
    chart = sorted({glyph for panel in eyes.values() for glyph in panel.values[1:]})
    assert len(chart) == 83 and 2 * len(SUPPORT) > 83
    master = random.Random(trial.MASTER_SEED)
    for _ in range(trial.NULL_COUNT):
        master.getrandbits(64)
    plant_seed = master.getrandbits(64)
    plants = positive_controls(eyes, chart, plant_seed)
    continuation_path = trial.RESULTS / "continuation.json"
    continuation = json.loads(continuation_path.read_text(encoding="utf-8"))["active_ciphertext_eyes"]
    eye = score(eyes, chart)
    for key, summary in eye["configurations"].items():
        assert all(continuation[key]["C"][score_id] == value for score_id, value in summary.items())
    menu = {"configurations": len(RULES),
            "active_length_pair_panel_pairs": sum(row["full"]["complete_pair_cases"] for row in continuation.values()),
            "active_length_pair_panel_triples": sum(row["full"]["pair_third_cases"] for row in continuation.values())}
    if law == "common_column":
        for _ in range(REPLICATES):
            master.getrandbits(64)
    draws, capped = [], []
    for i in range(1, REPLICATES + 1):
        if law == "per_panel":
            seed = master.getrandbits(64)
            packet, info = trial.make_null(eyes, seed)
            info = {"seed": seed, "panel_attempts_and_changes": info}
        else:
            for _ in range(8):
                packet, info = ab.coupled_null(eyes, master.getrandbits(64))
                if packet is not None:
                    break
                capped.append({"id": i, **info})
            if packet is None:
                break
        draws.append({"id": i, "packet": info, "score": score(packet, chart)})
        if i % 25 == 0:
            print(f"{law}: replayed {i}/{REPLICATES} nulls", flush=True)
    path = trial.RESULTS / f"calibration_{law}.json"
    receipt = {"command": f"python3 -B scripts/work/W307/calibrate.py {law}", "law": law,
               "protocol_sha256": trial.sha256(protocol.encode()), "master_seed": trial.MASTER_SEED,
               "plant_seed": plant_seed, "plants": plants, "menu": menu,
               "inputs": [trial.pin(p) for p in (trial.CSV_PATH, trial.JSON_PATH, continuation_path)],
               "code": [trial.pin(p) for p in (Path(__file__).resolve(), Path(ab.__file__).resolve(), trial.SCRIPT)],
               "eye": eye, "nulls": draws, "capped_attempts": capped,
               "tail": tail_report(eye, draws), "elapsed_seconds": time.perf_counter() - began}
    trial.write_json(path, receipt, indent=2)
    print(f"{path.relative_to(trial.ROOT)}: {receipt['tail']}, {receipt['elapsed_seconds']:.2f} seconds")


if __name__ == "__main__":
    main()
