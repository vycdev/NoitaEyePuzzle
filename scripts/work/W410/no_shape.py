"""Chart-independent opportunity ceiling without a raw gap-shape restriction."""

from collections import Counter, defaultdict
import json
from time import perf_counter

import erasure_oracle
from erasures import counts_for, least_erasure
from forecast_ceiling import audit_mask, selected_maxima
from free_starts import TEMPLATES, count_distinct_panels
import replay
from screen import PANELS, WIDTHS, blocks, load_csv, write_json


def enumerate_scores(left, right, template):
    inverted = defaultdict(list)
    literal_right = []
    for j, b in enumerate(right):
        cells = tuple(zip(b.text, template.reality))
        literal_right.append(cells)
        for key in cells:
            inverted[key].append(j)

    visits = 0
    histogram = Counter()
    best_locations = []
    qualified = []
    edge_weights = {}
    high = 0
    for a in left:
        keys = set(zip(a.text, template.splash))
        scores = [0] * len(right)
        for key in keys:
            for j in inverted[key]:
                scores[j] += 1
        for j, b in enumerate(right):
            if a.panel == b.panel:
                continue
            visits += 1
            ceiling = scores[j]
            direct = sum(pair in keys for pair in literal_right[j])
            assert ceiling == direct
            histogram[ceiling] += 1
            edge = (a.panel, b.panel)
            edge_weights[edge] = max(edge_weights.get(edge, 0), ceiling)
            if ceiling > high:
                high = ceiling
                best_locations = []
            if ceiling == high and len(best_locations) < 20:
                mask = audit_mask(a, b, template)
                assert len(mask) == ceiling
                best_locations.append([PANELS[a.panel], a.start, PANELS[b.panel], b.start, mask])
            if ceiling >= 8:
                h = counts_for(a.text, template.splash)
                t = counts_for(b.text, template.reality)
                cost = least_erasure(a, b, h, t, template.separator)
                assert cost == erasure_oracle.least(a, b, template)
                qualified.append({"splash": [PANELS[a.panel], a.start], "reality": [PANELS[b.panel], b.start],
                                  "forecast_ceiling": ceiling, "erasure_cost_up_to_four": cost})
    one, two = selected_maxima(edge_weights)
    independent_two = max((min(n0, n1) for (a0, b0), n0 in edge_weights.items()
                           for (a1, b1), n1 in edge_weights.items() if len({a0, b0, a1, b1}) == 4), default=0)
    assert one == high and two == independent_two and visits == count_distinct_panels(left, right)
    return {"pairs": visits, "opportunity_counts": histogram, "one_pair": one, "two_disjoint_pairs": two,
            "at_least_eight": qualified, "maximizing_pairs": best_locations}


def main():
    before = perf_counter()
    packet, csv_rows = load_csv()
    geometry = replay.audit_carriers(packet, csv_rows)
    settings = {}
    for template in TEMPLATES:
        base = {}
        for width in WIDTHS:
            left = list(blocks(packet, width, True, len(template.splash), free=True))
            right = list(blocks(packet, width, False, len(template.reality), free=True))
            for actual, side, nletters in ((left, True, len(template.splash)),
                                           (right, False, len(template.reality))):
                assert [(b.panel, b.start, b.text, b.slot) for b in actual] == list(
                    replay.windows(packet, geometry, width, side, nletters, free=True))
            base[width] = enumerate_scores(left, right, template)
        settings[template.key] = base
    receipt = {"settings": settings, "seconds": perf_counter() - before}
    write_json("without_gap_shape.json", receipt)
    print(json.dumps({base: {w: {k: row[k] for k in ("pairs", "one_pair", "two_disjoint_pairs", "at_least_eight")}
                             for w, row in widths.items()} for base, widths in settings.items()}, indent=2))


if __name__ == "__main__":
    main()
