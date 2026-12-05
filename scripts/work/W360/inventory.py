"""Anonymous character-inventory bounds and a weaker matched null."""

import json
import random
import time
from collections import Counter
from itertools import combinations

from scripts.work.W337.trial import PROSE
from scripts.work.W360 import model, oracle, trial

WIDTHS = (38, 53, 66)
PAIR_INDICES = tuple(combinations(range(9), 2))
HISTOGRAM_SEED = model.SEED * 100 + 2


def minimums(multiplicities, widths):
    counts = sorted(multiplicities, reverse=True)
    return tuple(sum(counts[width:]) for width in widths)


def minimums_oracle(sequence, widths):
    occupied = sum(1 << rank for rank in set(sequence))
    frequencies = Counter(sequence.count(rank) for rank in range(model.SIZE) if occupied >> rank & 1)
    outside = tuple(
        len(sequence) - sum(min(width, sum(n for k, n in frequencies.items() if k >= level))
                            for level in range(1, max(frequencies, default=0) + 1))
        for width in widths
    )
    return bin(occupied).count("1"), outside


def summarize(plain, widths=WIDTHS, independent=False):
    counts = tuple(map(Counter, plain))
    pair_counts = tuple(counts[i] + counts[j] for i, j in PAIR_INDICES)
    global_count = sum(counts, Counter())
    all_counts = (*counts, *pair_counts, global_count)
    metrics = tuple((len(c), minimums(c.values(), widths)) for c in all_counts)
    if independent:
        others = (*plain, *(plain[i] + plain[j] for i, j in PAIR_INDICES), sum(plain, ()))
        assert metrics == tuple(minimums_oracle(text, widths) for text in others)
    return {
        "panel_support": [n for n, _ in metrics[:9]],
        "pair_support": [n for n, _ in metrics[9:-1]],
        "full_support": metrics[-1][0],
        "pair_costs": [cost for _, cost in metrics[9:-1]],
        "full_cost": metrics[-1][1],
    }


def packet_metrics(output, independent=False):
    rank = {char: i for i, char in enumerate(model.ALPHABET)}
    return {label: summarize(tuple(tuple(map(rank.__getitem__, body)) for body in texts),
                             independent=independent)
            for label, texts in output.items()}


def rollup(table):
    full_support = min(row["full_support"] for row in table.values())
    pair_support = min(min(row["pair_support"]) for row in table.values())
    by_width = {}
    for i, width in enumerate(WIDTHS):
        pairs = [cost[i] for row in table.values() for cost in row["pair_costs"]]
        totals = [row["full_cost"][i] for row in table.values()]
        by_width[width] = {"surviving_setting_pairs": pairs.count(0),
                           "minimum_pair_cost": min(pairs), "minimum_full_cost": min(totals)}
    return {"minimum_pair_support": pair_support, "minimum_full_support": full_support,
            "widths": by_width}


def qualification(atlas, row_ids, chart):
    rng = random.Random(model.SEED * 100 + 3)
    for _ in range(128):
        stream = tuple(rng.randrange(7) for _ in range(rng.randrange(1, 25)))
        exact = tuple(min(sum(rank not in palette for rank in stream)
                          for palette in combinations(range(7), k)) for k in range(8))
        assert minimums(Counter(stream).values(), range(8)) == exact
        assert minimums_oracle(stream, range(8))[1] == exact
    left, right = tuple(range(34)), tuple(range(34, 68))
    assert minimums_oracle(left, (66,))[1] == minimums_oracle(right, (66,))[1] == (0,)
    assert minimums_oracle(left + right, (66,)) == (68, (2,))

    source_rank = {char: index for index, char in enumerate(model.ALPHABET)}
    chart_index = {glyph: rank for rank, glyph in enumerate(chart)}
    banks = tuple(" ".join(PROSE[side::2]) for side in range(2))
    attempts = []
    for setting in model.MENU:
        for attempt in range(1, 257):
            naming = rng.sample(range(model.SIZE), model.SIZE)
            packet = renamed_plant(setting, atlas, row_ids, chart, rng, banks, naming, source_rank)
            if packet is None:
                continue
            plain, encoded = packet
            assert tuple(model.decode(z, ids, setting, chart_index)
                         for z, ids in zip(encoded, row_ids)) == plain
            assert summarize(plain, independent=True)["full_cost"] == (0, 0, 0)
            attempts.append(attempt)
            break
        else:
            raise RuntimeError(f"Renamed control enrollment capped for {setting.label}")
    return attempts


def renamed_plant(setting, atlas, row_ids, chart, rng, banks, naming, source_rank):
    plain, encoded = [], []
    for i, (ids, panel) in enumerate(zip(row_ids, atlas)):
        bank = banks[i % 2]
        for _ in range(64):
            start = rng.randrange(len(bank) - len(ids) + 1)
            text = bank[start:start + len(ids)]
            ranks = tuple(naming[source_rank[ch]] for ch in text)
            raw = oracle.replay(ranks, panel[1], setting, chart, 123)
            if trial.no_doubles(raw[1:]):
                plain.append(ranks)
                encoded.append(raw)
                assert oracle.physical_values(oracle.draw_rows(raw, panel)) == raw
                break
        else:
            return None
    return tuple(plain), tuple(encoded)


def main():
    start = time.monotonic()
    raw, atlas, chart, row_ids, _ = trial.eye_input()
    attempts = qualification(atlas, row_ids, chart)
    path = model.GENERATED / "literal_outputs.json"
    saved = json.loads(path.read_text(encoding="utf-8"))
    eye = trial.run_packet(raw, atlas, chart, row_ids, observed=True)
    assert eye == saved["eye"]["readouts"]
    support = packet_metrics(eye, independent=True)

    hist_meta, hist_selected, hist_bulk = trial.run_nulls(
        raw, atlas, chart, row_ids, arm="histogram", count=39, seed=HISTOGRAM_SEED
    )
    summaries = {
        label: [
            rollup(packet_metrics(c["readouts"], independent=i in (0, 38)))
            for i, c in enumerate(bulk)
        ]
        for label, bulk in (("euler", saved["controls"]), ("histogram", hist_bulk))
    }
    hist_paths = [
        trial.write_json(model.GENERATED / "histogram_outputs.json", hist_bulk),
        trial.write(model.GENERATED / "histogram-selected.txt", trial.selected_readout(hist_selected)),
    ]
    receipt = {
        "widths": WIDTHS, "settings": len(model.MENU), "pair_order": PAIR_INDICES,
        "checks": {"tiny": 128, "disjoint_pair_fault": 1, "full_size_renamed_packets": len(attempts),
                   "renamed_plant_draws": attempts, "plant_seed": model.SEED * 100 + 3},
        "eye_by_setting": support, "eye_rollup": rollup(support), "null_rollups": summaries,
        "histogram_controls": hist_meta, "histogram_seed": HISTOGRAM_SEED,
        "histogram_read_cases": {label: data["case"] for label, data in hist_selected.items()},
        "outputs": hist_paths, "seconds": time.monotonic() - start,
    }
    trial.write_json(model.RESULTS / "inventory.json", receipt)
    print(receipt["eye_rollup"], receipt["seconds"])


if __name__ == "__main__":
    main()
