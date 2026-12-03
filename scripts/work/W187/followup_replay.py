"""Replay the geometry, transfer predictions and sampled nulls from CSV columns."""

import hashlib
import json
import random
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from time import perf_counter

from replay import NAMES, PHYSICAL, ROOT, bins, histogram, load_layout, replay_column


BAND, WIDTH, SCALE = 8, 15, 2520
DOSES = (0, 0.25, 0.5, 0.75, 1)


def training_map(rows, limit):
    values = sum(rows, [])
    return bins(histogram(values, 25), limit)


def evaluate(rows, assigned_east):
    sides = [[row for i, row in enumerate(rows) if row and (i in assigned_east) == side]
             for side in (True, False)]
    pooled = {"pooled_global": training_map(rows, 8)}
    local_e, local_w = [training_map(side, 8) for side in sides]
    totals = Counter()
    for col in range(WIDTH):
        e, w = [[panel[col] for panel in side] for side in sides]
        totals.update(replay_column(e, w, pooled, local_e, local_w))
    return {field: totals[field] / WIDTH
            for field in ("raw", "pooled_global", "pooled_column", "side_global", "side_column")}


def score_gains(values, matched):
    return (values["side_global"] - values["pooled_global"],
            values["side_column"] - values["pooled_column" if matched else "pooled_global"])


def rank(rows, matched=False, relaxed=False):
    donors = frozenset(i for i, row in enumerate(rows) if row)
    dictionary = {}
    by_label = []
    for side in combinations(range(len(rows)), 5):
        supported = donors.intersection(side)
        if len(supported) != 4 and not relaxed:
            continue
        if supported not in dictionary:
            dictionary[supported] = evaluate(rows, supported)
        by_label.append((len(supported), max(score_gains(dictionary[supported], matched))))
    physical_gains = score_gains(dictionary[donors.intersection(PHYSICAL)], matched)
    observed = max(physical_gains)
    total = sum(gain >= observed for _, gain in by_label)
    return total, physical_gains, by_label


def verify_rank(receipt, rows, matched=False, relaxed=False):
    observed, gains, labels = rank(rows, matched, relaxed)
    assert observed == receipt["rank"] and len(labels) == receipt["denominator"]
    assert gains == tuple(map(Fraction, receipt["physical_gains"]))
    for size, stratum in receipt["strata"].items():
        values = [g for n, g in labels if n == int(size)]
        assert len(values) == stratum["labels"]
        assert sum(g >= max(gains) for g in values) == stratum["at_least_physical"]
        assert sum(g == max(gains) for g in values) == stratum["ties"]


def local_labels(training, observed):
    available = dict(Counter(training).most_common())
    ranking = sorted(available, key=lambda value: (-available[value], value))
    return [(2 - min(ranking.index(v) // 2, 2)) if v in available else 0 for v in observed]


def verify_transfer(rows, transfer):
    donors = frozenset(i for i, row in enumerate(rows) if row)
    gains_by_panel = {}
    observations = 0
    for expected in transfer["unique_splits"]:
        east = set(expected["east_donors"])
        west = donors - east
        counts = Counter()
        assert len(east) == 4 and len(west) == 2
        for i, j in product(east, west):
            group_e = [rows[k] for k in sorted(east - {i})]
            group_w = [rows[k] for k in sorted(west - {j})]
            group_all = group_e + group_w
            pooled, emap, wmap = [training_map(group, 8) for group in (group_all, group_e, group_w)]
            for col in range(WIDTH):
                e, w = rows[i][col], rows[j][col]
                pc, ec, wc = [[panel[col] for panel in group] for group in (group_all, group_e, group_w)]
                p_e, p_w = local_labels(pc, (e, w))
                (e_side,), (w_side,) = local_labels(ec, (e,)), local_labels(wc, (w,))
                counts.update({"pooled_global": int(pooled[e] == pooled[w]), "side_global": int(emap[e] == wmap[w]),
                               "pooled_column": int(p_e == p_w), "side_column": int(e_side == w_side),
                               "both_unseen": int(e not in ec and w not in wc)})
                observations += 1
        gains = score_gains(counts, matched=True)
        value = Fraction(max(gains), len(east) * len(west) * WIDTH)
        assert value == Fraction(expected["maximum_gain"]) and counts == expected["counts"]
        gains_by_panel[frozenset(east)] = value
    physical = gains_by_panel[donors.intersection(PHYSICAL)]
    exact = list(combinations(range(9), 5))
    assert sum(gains_by_panel.get(donors.intersection(east), -2) >= physical for east in exact) == transfer["rank"]
    return observations


def check_position(rows, receipt):
    def check(sample, expected):
        assert evaluate(sample, PHYSICAL) == {field: Fraction(value, WIDTH * SCALE) for field, value in expected.items()}

    check(rows, receipt["physical"])
    digests = {}
    for mechanism, arm in receipt["arms"].items():
        generator = random.Random(arm["seed"])
        digest = hashlib.sha256()
        for i in range(2047):
            sample = []
            for row in rows:
                if not row:
                    sample.append([])
                    continue
                if mechanism == "permutation":
                    order = list(range(WIDTH))
                    generator.shuffle(order)
                else:
                    offset = generator.randrange(WIDTH)
                    order = [(j + offset) % WIDTH for j in range(WIDTH)]
                draw = [row[j] for j in order] + row[WIDTH:]
                digest.update(bytes(draw))
                sample.append(draw)
            if str(i) in arm["sample_scores"]:
                check(sample, arm["sample_scores"][str(i)])
        assert digest.hexdigest() == arm["digest_sha256"]
        digests[mechanism] = digest.hexdigest()
    return digests


def check_power(lengths, receipt):
    rng = random.Random(18706)
    samples = 0
    for dose in DOSES:
        settings = receipt[str(dose)]
        for i in range(256):
            labels = rng.sample(range(25), 25)
            trajectory = [rng.randrange(12) for _ in range(max(lengths))]
            common, separate = [], []
            for panel, width in enumerate(lengths):
                foreground = [rng.random() < dose for _ in range(width)]
                noise = rng.choices(labels, weights=range(25, 0, -1), k=width)
                common_row, separate_row = [], []
                for col in range(width):
                    if foreground[col]:
                        index = trajectory[col]
                        common_row.append(labels[index])
                        separate_row.append(labels[index + (0 if panel in PHYSICAL else 12)])
                    else:
                        common_row.append(noise[col])
                        separate_row.append(noise[col])
                common.append(common_row)
                separate.append(separate_row)
            if dose == 0:
                assert common == separate and settings["common"][i] == settings["separate"][i]
            if i < 4:
                for name, packet in (("common", common), ("separate", separate)):
                    cutoff, gains, _ = rank(packet)
                    assert [cutoff, *map(str, gains)] == settings[name][i]
                    samples += 1
    return samples


def main():
    started = perf_counter()
    out = ROOT / "results/work/W187"
    receipt = json.loads((out / "followup.json").read_text())
    plants = json.loads((ROOT / "generated/work_W187/plants.json").read_text())
    layout, values, _, _, _, _ = load_layout((BAND,))
    rows = [values[name][BAND] for name in NAMES]
    verify_rank(receipt["matched_baseline"], rows, matched=True)
    verify_rank(receipt["full_split_coverage"], rows, relaxed=True)

    rng = random.Random(18703)
    tie_checked = 0
    for i, result in enumerate(receipt["tie_order"]):
        chart = rng.sample(range(25), 25)
        if i < 8 or i >= len(receipt["tie_order"]) - 8:
            renamed = [[chart[v] for v in row] for row in rows]
            cutoff, gains, _ = rank(renamed)
            target = evaluate(renamed, PHYSICAL)
            assert [cutoff, *map(str, gains), str(target["pooled_global"])] == result
            tie_checked += 1

    predictions = {"eye": verify_transfer(rows, receipt["transfer"]["eye"])}
    for name, fixture in plants.items():
        band = [[5 * fixture["rows"][panel][BAND][col] + fixture["rows"][panel][BAND + 1][col]
                 for col in layout[panel][BAND]] for panel in NAMES]
        predictions[name] = verify_transfer(band, receipt["transfer"][name])
    result = {"geometry_rank_arms_checked": 2, "tie_renamings_checked": tie_checked,
              "transfer_predictions_checked": predictions, "position_draws_checked": 64,
              "position_digests": check_position(rows, receipt["position_controls"]),
              "power_packets_checked": check_power(list(map(len, rows)), receipt["power"])}
    result["runtime_seconds"] = perf_counter() - started
    (out / "followup_replay.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
