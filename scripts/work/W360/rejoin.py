"""Fresh structure-matched nulls for the width-66 inventory count."""

import random
import time
from collections import Counter, defaultdict
from itertools import combinations

from scripts.work.W306.sampling import euler_reorder
from scripts.work.W360 import model, oracle, trial

MENU = model.MENU + model.HYBRID_MENU
PAIRS = tuple(combinations(range(9), 2))
PAIR_LIMIT = 66
COUNT = 399
SEED = model.SEED * 100 + 8
EYE_SCORE = 2


def protect(raw):
    pins = [set(range(trial.PREFIX + 1)) | {len(row) - 1} for row in raw]
    shared_cells = 0
    for raw_index in range(1, max(map(len, raw))):
        by_label = defaultdict(list)
        for i, body in enumerate(raw):
            if raw_index < len(body):
                by_label[body[raw_index]].append(i)
        for panels in by_label.values():
            if len(panels) > 1:
                shared_cells += len(panels) * (raw_index > trial.PREFIX)
                for i in panels:
                    pins[i].add(raw_index)
    return tuple(tuple(sorted(row)) for row in pins), shared_cells


def segmented_euler(raw, pins, rng):
    bodies = []
    for row, anchors in zip(raw, pins):
        z = list(row)
        for left, right in zip(anchors, anchors[1:]):
            if right - left > 2:
                z[left:right + 1] = euler_reorder(row[left:right + 1], rng, protected=0)
        bodies.append(tuple(z))
    return tuple(bodies)


def relabel(raw, chart, rng):
    variable = tuple(glyph for glyph in chart if glyph != model.MARKER)
    renamed = rng.sample(variable, len(variable))
    chart_map = dict(zip(variable, renamed))
    chart_map[model.MARKER] = model.MARKER
    assert set(chart_map) == set(chart_map.values()) == set(chart)
    return tuple((row[0],) + tuple(chart_map[glyph] for glyph in row[1:]) for row in raw)


def verify(raw, output, pins, mode):
    assert all(len(a) == len(b) and a[:2] == b[:2] and trial.no_doubles(b[1:])
               for a, b in zip(raw, output))
    if mode == "protected-euler":
        for a, b, anchors in zip(raw, output, pins):
            assert all(a[t] == b[t] for t in anchors)
            assert Counter(a) == Counter(b)
            assert Counter(zip(a, a[1:])) == Counter(zip(b, b[1:]))
    else:
        pairs = {(x, y) for a, b in zip(raw, output) for x, y in zip(a[1:], b[1:])}
        assert len(pairs) == len({x for x, _ in pairs}) == len({y for _, y in pairs}) == 83


def enrollment(raw, chart, pins, rng, mode):
    seen = {raw}
    for case in range(1, COUNT + 1):
        excluded = []
        for _ in range(100):
            seed = rng.getrandbits(64)
            draw = random.Random(seed)
            packet = segmented_euler(raw, pins, draw) if mode == "protected-euler" else relabel(raw, chart, draw)
            if packet not in seen:
                verify(raw, packet, pins, mode)
                seen.add(packet)
                changed = sum(x != y for a, b in zip(raw, packet) for x, y in zip(a[2:], b[2:]))
                yield case, seed, packet, changed, excluded
                break
            excluded.append(seed)
        else:
            raise RuntimeError(f"Control enrollment cap at {mode} draw {case}")


def bits(ranks):
    mask = 0
    for p in ranks:
        mask |= 1 << p
    return mask


def setting_pairs(ranked, layouts):
    accepted = []
    for setting, rows in zip(MENU, layouts):
        panel_masks = []
        for z, layout in zip(ranked, rows):
            panel_masks.append(bits(
                rank
                for indices, key in layout
                for rank in model.decode_block(tuple(z[i] for i in indices), key, setting.law == "parallel")
            ))
        accepted.extend((setting.label, trial.SHORT_NAMES[i], trial.SHORT_NAMES[j])
                        for i, j in PAIRS
                        if bin(panel_masks[i] | panel_masks[j]).count("1") <= PAIR_LIMIT)
    return accepted


def independent_pairs(raw, atlas, chart):
    accepted = []
    for setting in MENU:
        ranks = []
        for row, panel in zip(raw, atlas):
            p = oracle.replay(row, panel[1], setting, chart)
            encoded = oracle.replay(p, panel[1], setting, chart, row[0])
            assert encoded == row
            assert oracle.physical_values(oracle.draw_rows(encoded, panel)) == row
            ranks.append(set(p))
        accepted.extend((setting.label, trial.SHORT_NAMES[i], trial.SHORT_NAMES[j])
                        for i, j in PAIRS if len(ranks[i].union(ranks[j])) <= PAIR_LIMIT)
    return accepted


def ranked_packet(raw, chart_index):
    return [tuple(chart_index[glyph] for glyph in panel[2:]) for panel in raw]


def main():
    before, cpu = time.monotonic(), time.process_time()
    raw, atlas, chart, row_ids, _ = trial.eye_input()
    pins, shared_cells = protect(raw)
    chart_index = {glyph: rank for rank, glyph in enumerate(chart)}
    layouts = [tuple(tuple(model.blocks(ids, setting)) for ids in row_ids) for setting in MENU]
    eye = setting_pairs(ranked_packet(raw, chart_index), layouts)
    assert eye == independent_pairs(raw, atlas, chart)
    assert len(eye) == EYE_SCORE
    rng = random.Random(SEED)
    controls = {}
    for mode in ("protected-euler", "rank-renaming"):
        report = []
        for case, seed, packet, changed, excluded in enrollment(raw, chart, pins, rng, mode):
            result = setting_pairs(ranked_packet(packet, chart_index), layouts)
            replayed = len(result) >= EYE_SCORE or case in (1, COUNT)
            if replayed:
                assert result == independent_pairs(packet, atlas, chart)
            report.append({"case": case, "seed": seed, "changed_cells": changed,
                           "excluded_seeds": excluded, "score": len(result),
                           "independently_replayed": replayed})
            if time.process_time() - cpu > 900:
                raise TimeoutError("Fresh support control CPU cap")
        hist = Counter(row["score"] for row in report)
        count = sum(row["score"] >= EYE_SCORE for row in report)
        controls[mode] = {"score_histogram": dict(sorted(hist.items())),
                          "inclusive_tail": (1 + count) / (COUNT + 1),
                          "corrected_tail": min(1.0, 2 * (1 + count) / (COUNT + 1)), "draws": report}
        print(mode, dict(sorted(hist.items())), controls[mode]["corrected_tail"], flush=True)
    receipt = {"seed": SEED, "settings": len(MENU), "panels_pairs": len(PAIRS),
               "observed_count": len(eye), "observed_survivors": eye, "protected_cells": tuple(map(len, pins)),
               "post_prefix_agreement_cells_counting_all_panels": shared_cells,
               "controls": controls, "seconds": time.monotonic() - before,
               "cpu_seconds": time.process_time() - cpu}
    trial.write_json(model.RESULTS / "rejoin.json", receipt)


if __name__ == "__main__":
    main()
