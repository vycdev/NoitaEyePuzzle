"""Correct the score for band selection and predict wholly held-out row bands."""

import json
import random
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from time import perf_counter

from overlap import EAST, INPUT, NAMES, RESULT, SCALE, build_bins, extract, global_bins, scaled_jaccard, score_band, values_at
from replay import bins, histogram, load_layout, overlap as exact_overlap


SPLITS = tuple(combinations(range(9), 5))
PHYSICAL = SPLITS.index(EAST)
FIELDS = ("pooled_global", "pooled_local", "side_global", "side_local")
OUT = RESULT.parent / "band_transfer.json"


def column_bins(rows):
    width = max(map(len, rows), default=0)
    return {col: build_bins(values_at(rows, col), 2) for col in range(width)}


def held_out(data):
    output = {}
    for band, validation in data.items():
        training = {i: [panel[i] for b, panel in data.items() if b != band] for i in range(9)}
        all_train = [row for rows in training.values() for row in rows]
        pooled = global_bins(all_train, 8)
        pooled_columns = column_bins(all_train)
        scores = []
        test = tuple(tuple(row[col] if col < len(row) else None for row in validation)
                     for col in range(max(map(len, validation))))
        for side in SPLITS:
            opposite = tuple(i for i in range(9) if i not in side)
            columns = []
            for col, entries in enumerate(test):
                e = [entries[i] for i in side if entries[i] is not None]
                w = [entries[i] for i in opposite if entries[i] is not None]
                if len(e) >= 4 and len(w) >= 2:
                    columns.append((col, e, w))
            if not columns:
                scores.append(None)
                continue
            et, wt = [[row for i in half for row in training[i]] for half in (side, opposite)]
            emap, wmap = [global_bins(group, 8) for group in (et, wt)]
            local_e, local_w = [column_bins(group) for group in (et, wt)]
            totals = defaultdict(int)
            for col, e, w in columns:
                totals["pooled_global"] += scaled_jaccard([pooled[v] for v in e], [pooled[v] for v in w])
                ec, wc, pc = [mapping.get(col, {}) for mapping in (local_e, local_w, pooled_columns)]
                totals["pooled_local"] += scaled_jaccard([pc.get(v, 0) for v in e], [pc.get(v, 0) for v in w])
                totals["side_global"] += scaled_jaccard([emap[v] for v in e], [wmap[v] for v in w])
                totals["side_local"] += scaled_jaccard([ec.get(v, 0) for v in e], [wc.get(v, 0) for v in w])
            scores.append((len(columns), {key: Fraction(totals[key], len(columns) * SCALE) for key in FIELDS}))
        output[band] = scores
    return output


def within_band(data):
    mapping = dict(zip(FIELDS, ("pooled_8", "pooled_column", "side_global", "side_column")))
    output = {}
    for band, rows in data.items():
        _, scores = score_band(rows)
        output[band] = [(len(columns), {field: Fraction(sum(col[key] for col in columns), len(columns) * SCALE)
                                       for field, key in mapping.items()}) if columns else None
                        for _, columns in scores]
    return output


def gain(score, calibration):
    _, avg = score
    if calibration == "matched":
        return max(avg["side_global"] - avg["pooled_global"], avg["side_local"] - avg["pooled_local"])
    if calibration == "pooled_only":
        return avg["pooled_local"] - avg["pooled_global"]
    return max(avg["side_global"], avg["side_local"]) - avg["pooled_global"]


def summarize(stats, calibration="original"):
    tested = {band: values for band, values in stats.items() if any(item is not None for item in values)}
    maximums = [max(gain(x, calibration) for x in cell if x is not None) for cell in zip(*tested.values())]
    target = gain(stats[8][PHYSICAL], calibration)
    physical_maximum = maximums[PHYSICAL]
    per_band = {}
    for band, values in stats.items():
        actual = values[PHYSICAL]
        summary = {"eligible_labels": sum(value is not None for value in values)}
        if actual is not None:
            observed = gain(actual, calibration)
            summary.update({"physical_columns": actual[0], "averages": {k: str(v) for k, v in actual[1].items()},
                            "physical_max_gain": str(observed),
                            "band_rank": sum(gain(x, calibration) >= observed for x in values if x is not None)})
        per_band[band] = summary
    counts = {str(x): maximums.count(x) for x in sorted(set(maximums))}
    return {"band_8_gain": str(target), "band_8_rank_adjusted_for_bands": sum(x >= target for x in maximums),
            "max_gain": str(physical_maximum), "max_rank": sum(x >= physical_maximum for x in maximums),
            "max_histogram": counts, "per_band": per_band}


def independent(data, held):
    """Rebuild the maps from direct count vectors and verify every fraction."""
    output = {}
    for band, validation in data.items():
        source = [panels for group, panels in data.items() if (group != band) == held]
        width = max(map(len, validation))
        series = []
        pooled_flat = [row for panels in source for row in panels]
        pooled_chart = bins(histogram(sum(pooled_flat, []), 25), 8)

        def exact_columns(rows):
            result = []
            for col in range(width):
                marks = [row[col] for row in rows if len(row) > col]
                labels = bins(histogram(marks, 25), 2)
                result.append({v: labels[v] for v in marks})
            return result

        pooled_cols = exact_columns(pooled_flat)
        for east in SPLITS:
            ge, gw = [[i for i in range(9) if (i in east) == value] for value in (True, False)]
            eval_cols = []
            for col in range(width):
                e, w = [[validation[i][col] for i in group if len(validation[i]) > col] for group in (ge, gw)]
                if len(e) >= 4 and len(w) >= 2:
                    eval_cols.append((col, e, w))
            if not eval_cols:
                series.append(None)
                continue
            sources = [[panels[i] for i in group for panels in source] for group in (ge, gw)]
            e_chart, w_chart = [bins(histogram(sum(rows, []), 25), 8) for rows in sources]
            e_cols, w_cols = [exact_columns(rows) for rows in sources]
            sums = defaultdict(Fraction)
            for col, e, w in eval_cols:
                sums["pooled_global"] += exact_overlap([pooled_chart[x] for x in e], [pooled_chart[x] for x in w])
                common = pooled_cols[col]
                sums["pooled_local"] += exact_overlap([common.get(x, 0) for x in e], [common.get(x, 0) for x in w])
                sums["side_global"] += exact_overlap([e_chart[x] for x in e], [w_chart[x] for x in w])
                sums["side_local"] += exact_overlap([e_cols[col].get(x, 0) for x in e], [w_cols[col].get(x, 0) for x in w])
            series.append((len(eval_cols), {field: sums[field] / len(eval_cols) for field in FIELDS}))
        output[band] = series
    return output


def controls(data):
    rng = random.Random(18708)
    widest = max(len(row) for band in data.values() for row in band)
    counts = {calibration: {"separate": [], "common": []} for calibration in ("original", "matched")}
    for trial in range(32):
        chars = rng.sample(range(25), 25)
        latent = [rng.randrange(12) for _ in range(widest)]
        separate, common = defaultdict(list), defaultdict(list)
        for band, samples in data.items():
            for i, row in enumerate(samples):
                uses_latent = [rng.random() < 0.75 for _ in row]
                noise = rng.choices(chars, weights=range(25, 0, -1), k=len(row))
                side_offset = 0 if i in EAST else 12
                for population, offset in ((separate, side_offset), (common, 0)):
                    population[band].append([chars[latent[col] + offset] if use else noise[col]
                                             for col, use in enumerate(uses_latent)])
        for name, packet in (("separate", separate), ("common", common)):
            fitted = held_out(packet)
            if trial < 4:
                assert fitted == independent(packet, held=True)
            for name_of_test in counts:
                s = summarize(fitted, name_of_test)
                counts[name_of_test][name].append([s["band_8_rank_adjusted_for_bands"], s["band_8_gain"], s["max_rank"]])
    return counts


def separate_unseen(data):
    """Score band 8 after giving unseen marks disjoint categories in the two groups."""
    train = [[row for band, rows in data.items() if band != 8 for i, row in enumerate(rows)
              if (i in EAST) == on_east] for on_east in (True, False)]
    pooled = train[0] + train[1]
    heldout = [[row for i, row in enumerate(data[8]) if (i in EAST) == on_east and row]
               for on_east in (True, False)]
    sums = {}
    for field in FIELDS:
        know, count, score = 0, 0, Fraction()
        for col, cells in enumerate(zip(zip(*heldout[0]), zip(*heldout[1]))):
            per_side = train if field.startswith("side") else (pooled, pooled)
            outputs = []
            for side_index, (group, marks) in enumerate(zip(per_side, cells)):
                local = field.endswith("local")
                training = values_at(group, col) if local else [value for row in group for value in row]
                rank = build_bins(training, 2 if local else 8)
                outputs.append([rank.get(value, 3 + side_index * 25 + value) for value in marks])
                know += sum(value in rank for value in marks)
                count += len(marks)
            score += exact_overlap(*outputs)
        sums[field] = {"training_known": know, "total": count, "separate_unseen_average": str(score / 15)}
    return sums


def check_separate_unseen(data, scores):
    train_by_panel = list(zip(*(rows for b, rows in data.items() if b != 8)))
    for field in FIELDS:
        known, jaccards = 0, []
        for col in range(15):
            chart_sets = []
            for label, slot in enumerate((True, False)):
                seen = []
                for i, chunks in enumerate(train_by_panel):
                    if field.startswith("side") and (i in EAST) != slot:
                        continue
                    for row in chunks:
                        if field.endswith("local"):
                            seen.extend(row[col:col + 1])
                        else:
                            seen.extend(row)
                freq = histogram(seen, 25)
                chart = bins(freq, 2 if field.endswith("local") else 8)
                trial = [row[col] for i, row in enumerate(data[8]) if row and (i in EAST) == slot]
                supports = [(chart[mark],) if freq[mark] else ("unseen", label, mark) for mark in trial]
                chart_sets.append(set(supports))
                known += sum(freq[mark] > 0 for mark in trial)
            a, b = chart_sets
            jaccards.append(Fraction(len(a & b), len(a | b)))
        assert known == scores[field]["training_known"]
        assert sum(jaccards) / 15 == Fraction(scores[field]["separate_unseen_average"])


def main():
    started = perf_counter()
    messages = json.loads(INPUT.read_text())["messages"]
    bands = list(range(2, max(len(m["rows"]) for m in messages.values()), 2))
    _, data, _ = extract(messages, bands)
    _, recovered, _, _, _, _ = load_layout(bands)
    physical = {band: [recovered[n][band] for n in NAMES] for band in bands}
    assert data == physical
    fitted, withheld = within_band(data), held_out(data)
    assert fitted == independent(physical, held=False)
    assert withheld == independent(physical, held=True)
    control_packets = controls(data)
    disjoint = separate_unseen(physical)
    check_separate_unseen(physical, disjoint)
    result = {"bands": bands, "length_by_panel": {band: list(map(len, rows)) for band, rows in data.items()},
              "in_sample": summarize(fitted), "held_out": summarize(withheld), "control_packets": control_packets["original"],
              "held_out_matched": summarize(withheld, "matched"), "held_out_pooled_only": summarize(withheld, "pooled_only"),
              "held_out_disjoint_fallback": disjoint, "matched_control_packets": control_packets["matched"],
              "replayed_control_packet_pairs": 4}
    result["runtime_seconds"] = perf_counter() - started
    OUT.write_text(json.dumps(result, indent=2) + "\n")
    print("Band menu", bands, "ranks", result["in_sample"]["band_8_rank_adjusted_for_bands"],
          result["held_out"]["band_8_rank_adjusted_for_bands"], "seconds", result["runtime_seconds"])


if __name__ == "__main__":
    main()
