"""Chart-independent forecast opportunities for the fixed W410 slot geometries."""

from collections import Counter
import json
from random import Random
from time import perf_counter

from controls import controls_iter, grade_at_anchor
from erasures import counts_for, least_erasure, shape_index
from free_starts import N_NULL, NULL_SEEDS, TEMPLATES, Template, randomize
import replay
from screen import (ARMS, OUT, PANELS, PREFIX, WIDTHS, Block, Panel, blocks, euler_reorder,
                    load_csv, matching, profile, write_json)


def prepare(packet, template):
    return {
        width: list(shape_index(
            [(row, None) for row in blocks(packet, width, True, len(template.splash), free=True)],
            [(row, None) for row in blocks(packet, width, False, len(template.reality), free=True)],
        )) for width in WIDTHS
    }


def raw_mask(a, b, template):
    head = set(zip(a.text, template.splash))
    return tuple(i for i, pair in enumerate(zip(b.text, template.reality)) if pair in head)


def audit_mask(a, b, template):
    head_by_name = {
        letter: [i for i, value in enumerate(template.splash) if value == letter]
        for letter in set(template.splash)
    }
    return tuple(i for i, letter in enumerate(template.reality)
                 if any(a.text[j] == b.text[i] for j in head_by_name.get(letter, ())))


def selected_maxima(edges):
    greatest = max(edges.values(), default=0)
    for count in range(greatest, 0, -1):
        possible = {edge for edge, weight in edges.items() if weight >= count}
        if matching(possible) >= 2:
            return greatest, count
    return greatest, 0


def scan(prepared, template, audit=False):
    results = {}
    for width, pairs in prepared.items():
        edges = {arm: {} for arm in ARMS}
        pure = {arm: {} for arm in ARMS}
        counts = {arm: Counter() for arm in ARMS}
        examples = {arm: [] for arm in ARMS}
        eligible = {arm: [] for arm in ARMS}
        for arm, a, b, _, _ in pairs:
            mask = raw_mask(a, b, template)
            pair = (a.panel, b.panel)
            n = len(mask)
            edges[arm][pair] = max(edges[arm].get(pair, 0), n)
            letters = sum(template.reality[i] != "_" for i in mask)
            pure[arm][pair] = max(pure[arm].get(pair, 0), letters)
            counts[arm][n] += 1
            if audit:
                assert mask == audit_mask(a, b, template)
                witness = {"splash": [PANELS[a.panel], a.start], "reality": [PANELS[b.panel], b.start],
                           "opportunities": mask, "letter_opportunities": letters}
                if not examples[arm] or n > len(examples[arm][0]["opportunities"]):
                    examples[arm] = [witness]
                elif n == len(examples[arm][0]["opportunities"]):
                    examples[arm].append(witness)
                if n >= 8:
                    witness["exact_stationary_erasure_cost"] = least_erasure(
                        a, b, counts_for(a.text, template.splash), counts_for(b.text, template.reality),
                        template.separator, limit=len(a.text) + len(b.text))
                    eligible[arm].append(witness)
        for arm in ARMS:
            whole_maxima, letter_maxima = selected_maxima(edges[arm]), selected_maxima(pure[arm])
            setting = {"one_pair": whole_maxima[0], "two_disjoint_pairs": whole_maxima[1],
                       "letter_only_one_pair": letter_maxima[0], "letter_only_two_disjoint_pairs": letter_maxima[1],
                       "opportunity_counts": counts[arm]}
            if audit:
                for edge_tally, maxima in ((edges[arm], whole_maxima), (pure[arm], letter_maxima)):
                    independently_two = max(
                        (min(n0, n1) for (a0, b0), n0 in edge_tally.items()
                         for (a1, b1), n1 in edge_tally.items() if len({a0, b0, a1, b1}) == 4), default=0)
                    assert independently_two == maxima[1]
                setting["maximizing_pairs"] = examples[arm][:12]
                setting["forecasts_at_least_eight"] = eligible[arm]
            results[f"{template.key}_{arm}_{width}"] = setting
    return results


def conflicts_certificate(packet, template):
    result = []
    for span in blocks(packet, 2, True, len(template.splash), free=True):
        physical = packet[span.panel]
        conflict = next(((i, j, glyph) for i, glyph in enumerate(span.text)
                         for j in range(i + 1, len(span.text))
                         if glyph == span.text[j] and template.splash[i] != template.splash[j]), None)
        assert conflict is not None
        i, j, glyph = conflict
        x, y = span.start + i, span.start + j
        assert physical.body[x] == physical.body[y] == glyph
        assert (i, j) in profile(span.text, template.splash).conflicts
        max_width = min(4, len(physical.body) - span.start - len(template.splash))
        result.append([PANELS[span.panel], span.start, max_width, x, y, glyph])
    return result


def qualify(packet):
    checks = Counter()
    for _, _, width, _, plants, _, mates, _ in controls_iter(packet):
        for plant in plants:
            a, b, outcome = grade_at_anchor(mates[0], plant, width)
            assert raw_mask(a, b, TEMPLATES[0]) == audit_mask(a, b, TEMPLATES[0]) == outcome[1] == plant.mask
            checks[len(plant.mask)] += 1
    for width in WIDTHS:
        left = Block(0, 1, tuple(range(7)), tuple(range(8, 8 + width)))
        right = Block(1, 1, tuple(range(8)), left.slot)
        tiny = Template("opportunity", "ABCDEFG", "ABCDEFGH")
        assert raw_mask(left, right, tiny) == audit_mask(left, right, tiny) == tuple(range(7))
    return checks


def scores(rows):
    return (max(row["one_pair"] for row in rows.values()),
            max(row["two_disjoint_pairs"] for row in rows.values()))


def main():
    before = perf_counter()
    packet, csv_rows = load_csv()
    replay.audit_carriers(packet, csv_rows)
    control = qualify(packet)
    erasure = json.loads((OUT / "erasures.json").read_text(encoding="utf-8"))
    preparations = {template.key: prepare(packet, template) for template in TEMPLATES}
    results, certs = {}, {}
    for template in TEMPLATES:
        results.update(scan(preparations[template.key], template, audit=True))
        certs[template.key] = conflicts_certificate(packet, template)
    for setting, row in results.items():
        assert sum(row["opportunity_counts"].values()) == erasure["eye"][setting]["census"].get("shape", 0)
    eye = scores(results)
    nulls = {}
    for family, seed in NULL_SEEDS.items():
        one, two = Counter(), Counter()
        trials = Random(seed)
        for _ in range(N_NULL):
            rng = Random(trials.getrandbits(64))
            if family == "euler":
                surrogate = tuple(Panel(euler_reorder(p.body, rng, protected=PREFIX), p.starts) for p in packet)
            joint = {}
            for template in TEMPLATES:
                if family == "euler":
                    joint.update(scan(prepare(surrogate, template), template))
                else:
                    new_splash, _ = randomize(template.splash, rng)
                    new_reality, _ = randomize(template.reality, rng)
                    decoy = Template(template.key, new_splash, new_reality, template.separator)
                    joint.update(scan(preparations[template.key], decoy))
            best_one, best_two = scores(joint)
            one[best_one] += 1
            two[best_two] += 1
        nulls[family] = {"one_pair": one, "two_pairs": two,
                         "tail_numerator": 1 + sum(n for k, n in two.items() if k >= eye[1]),
                         "tail_denominator": N_NULL + 1}
    receipt = {"eye_score": eye, "eye": results, "controls": control, "nulls": nulls,
               "stationary_splash_conflicts": certs, "seconds": perf_counter() - before}
    write_json("forecast_ceiling.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("eye_score", "nulls", "seconds")}, indent=2))


if __name__ == "__main__":
    main()
