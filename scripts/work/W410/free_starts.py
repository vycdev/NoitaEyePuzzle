"""W410 follow-up for arbitrary forward starts and explicit word separators."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, product
import json
from random import Random
from string import ascii_uppercase
from time import perf_counter

import replay
from screen import (ARMS, PANELS, PREFIX, REALITY, SPLASH, WIDTHS, Panel, blocks, check_packet,
                    consistent_pair_of_pairs, euler_reorder, evaluate, load_csv,
                    matching, no_doubles, profile, witness_summary, write_json)


@dataclass(frozen=True)
class Template:
    key: str
    splash: str
    reality: str
    separator: str = ""


TEMPLATES = (Template("joined", SPLASH, REALITY),
             Template("spaced", "SPLASH_SOUND_COULD_BE_HEARD_WHEN_APPROACHING_",
                      "_MIGHT_AFFECT_YOUR_REALITY", "_"))
N_NULL = 399
CONTROL_SEED = 20261203430
NULL_SEEDS = {"quote_classes": 20261203431, "euler": 20261203432}


def count_distinct_panels(left, right):
    left_panels = Counter(b.panel for b in left)
    right_panels = Counter(b.panel for b in right)
    return sum(l * (len(right) - right_panels[p]) for p, l in left_panels.items())


def prepare(packet, template, widths=None):
    rows = []
    for width in WIDTHS:
        left = list(blocks(packet, width, True, len(template.splash), free=True))
        right = list(blocks(packet, width, False, len(template.reality), free=True))
        head = [(item, profile(item.text, template.splash)) for item in left]
        tail = [(item, profile(item.text, template.reality)) for item in right]
        if widths is not None:
            for products, left_side, text in ((head, True, template.splash), (tail, False, template.reality)):
                independent = list(replay.windows(packet, widths, width, left_side, len(text), free=True))
                assert [(b.panel, b.start, b.text, b.slot) for b, _ in products] == independent
                for item, pf in products:
                    groups, conflict = replay.grouped(item.text, text)
                    assert bool(pf.conflicts) == conflict
                    if not conflict:
                        assert groups == {g: {c} for g, c in pf.names.items()}
        rows.append((width, left, right, [(b, p) for b, p in head if not p.conflicts],
                     [(b, p) for b, p in tail if not p.conflicts]))
    return rows


def gap_has_separator(left, right, head, tail):
    return any(head.names.get(g) == "_" or tail.names.get(g) == "_" for g in left.slot + right.slot)


def check(left, right, head, tail, template, audit=False):
    stage, mask, correct, arms = evaluate(left, right, head, tail, template.reality)
    if stage == "hit" and template.separator and gap_has_separator(left, right, head, tail):
        stage = "gap_separator"
    if audit:
        lrow = (left.panel, left.start, left.text, left.slot)
        rrow = (right.panel, right.start, right.text, right.slot)
        independent = replay.check_pair(lrow, rrow, replay.grouped(left.text, template.splash),
                                        replay.grouped(right.text, template.reality), template.reality)
        expected = independent[0]
        if expected == "hit" and template.separator:
            spaces = {glyph for glyph, name in zip(left.text + right.text,
                                                   template.splash + template.reality) if name == "_"}
            if spaces.intersection(left.slot + right.slot):
                expected = "gap_separator"
        assert (stage, mask, correct, arms) == (expected, *independent[1:])
    return stage, mask, arms


def relabel(p, mapping):
    return type(p)({g: mapping[c] for g, c in p.names.items()}, p.conflicts, p.positions)


def scan_prepared(prepared, template, detail=False, audit=False, relabeling=None):
    evaluations, settings = {}, {}
    for width, left_all, right_all, left_valid, right_valid in prepared:
        if relabeling is not None:
            head_map, tail_map = relabeling
            left_valid = [(b, relabel(p, head_map)) for b, p in left_valid]
            right_valid = [(b, relabel(p, tail_map)) for b, p in right_valid]
        pairs = Counter()
        leading = Counter()
        hits = {arm: [] for arm in ARMS}
        for (left, head), (right, tail) in product(left_valid, right_valid):
            if left.panel == right.panel:
                continue
            stage, mask, arms = check(left, right, head, tail, template, audit)
            pairs[stage] += 1
            if stage != "wrong_forecast":
                leading[len(mask)] += 1
            if stage == "hit":
                for arm in arms:
                    hits[arm].append((left, right, mask))
        for arm, found in hits.items():
            edges = {(left.panel, right.panel) for left, right, _ in found}
            matched = matching(edges)
            if audit:
                assert matched == replay.brute_disjoint(edges)
            row = {"placements": len(found), "disjoint": matched}
            if detail:
                row["same_chart_witness"] = consistent_pair_of_pairs(
                    found, template.splash, template.reality, template.separator
                )
                row["hits"] = [
                    dict(witness_summary(*hit), letter_forecasts=sum(template.reality[i] != "_" for i in hit[2]))
                    for hit in found
                ]
            settings[f"{template.key}_{arm}_{width}"] = row
        if detail:
            evaluations[width] = {
                "standalone_opportunities": [len(left_all), len(right_all)],
                "pairs_in_menu": count_distinct_panels(left_all, right_all),
                "pairs_both_clauses_compatible": count_distinct_panels(
                    [b for b, _ in left_valid], [b for b, _ in right_valid]),
                "splash_compatible": [[PANELS[b.panel], b.start] for b, _ in left_valid],
                "reality_compatible": [[PANELS[b.panel], b.start] for b, _ in right_valid],
                "paired_stages": dict(pairs), "noncontradictory_forecast_counts": dict(leading),
            }
    return settings, evaluations


def randomize(text, rng):
    slots = defaultdict(list)
    for letter, count in sorted(Counter(text).items()):
        if letter != "_":
            slots[count].append(letter)
    mapping = {"_": "_"}
    for names in slots.values():
        mapping.update(zip(names, rng.sample(names, len(names))))
    new_text = "".join(mapping[letter] for letter in text)
    assert Counter(new_text) == Counter(text) and len(set(mapping.values())) == len(mapping)
    return new_text, mapping


def aliased_text(text, chart, recurring):
    wire = []
    seen = defaultdict(int)
    for letter in text:
        if recurring:
            alias = seen[letter] % 2
        else:
            alias = int(bool(wire) and wire[-1] == chart[letter][0])
        wire.append(chart[letter][alias])
        seen[letter] += 1
    assert no_doubles(wire)
    return tuple(wire)


def off_start(panel, width, text, rng):
    return rng.choice(tuple(i for i in range(1, len(panel.body) - width - len(text) + 1)
                            if i not in panel.starts))


def fill(packet, fixed, inventory, rng):
    tape = [[66] + [None] * (len(panel.body) - 1) for panel in packet]
    for where, start, wire in fixed:
        assert all(glyph is None for glyph in tape[where][start : start + len(wire)])
        tape[where][start : start + len(wire)] = wire
    missing = set(inventory) - {g for body in tape for g in body}
    for body in tape:
        for i in range(1, len(body)):
            if body[i] is None:
                forbidden = {body[j] for j in (i - 1, i + 1) if j < len(body)}
                body[i] = rng.choice(sorted((missing - forbidden) or (set(inventory) - forbidden)))
                missing.discard(body[i])
    assert not missing
    result = tuple(Panel(tuple(body), frame.starts) for body, frame in zip(tape, packet))
    check_packet(result)
    return result


def control_pairs(packet, widths):
    rng = Random(CONTROL_SEED)
    inventory = sorted({g for pane in packet for g in pane.body})
    rows = []
    for template, arm in product(TEMPLATES, ARMS):
        for trial in range(6):
            slot_width = 2 + trial % 3 if arm == "literal" else 3 + trial % 2
            keys = rng.sample(inventory, len(inventory))
            chart = {c: keys[3 * i : 3 * i + 3] for i, c in enumerate(ascii_uppercase + "_")}
            head = aliased_text(template.splash, chart, True)
            tail = aliased_text(template.reality, chart, False)
            known_tail = tuple(i for i, glyph in enumerate(tail) if glyph in head)
            assert len(known_tail) >= 8
            shape = tuple(range(slot_width)) if arm == "literal" else (0, 1, 0, 1)[:slot_width]
            revealed = rng.sample("JKQVXZ", max(shape) + 1)
            alias_right = int(arm == "pattern")
            g1 = tuple(chart[revealed[i]][0] for i in shape)
            g2 = tuple(chart[revealed[i]][alias_right] for i in shape)
            expect_negative = "wrong_forecast" if not template.separator else "gap_separator"
            if template.separator:
                labels = ["_", *revealed[1:]]
                n1 = tuple(chart[labels[i]][int(i == 0)] for i in shape)
                n2 = tuple(chart[labels[i]][1 + alias_right if i == 0 else alias_right] for i in shape)
                if arm == "literal":
                    n2 = n1
                n_tail = tail
            else:
                n1, n2 = g1, g2
                n_tail = None
                for i, j in combinations(known_tail, 2):
                    if template.reality[i] == template.reality[j]:
                        continue
                    altered = list(tail)
                    altered[i], altered[j] = altered[j], altered[i]
                    if no_doubles((n2[-1], *altered)):
                        n_tail = tuple(altered)
                        break
                assert n_tail is not None and Counter(n_tail) == Counter(tail)
            placements = []
            positive, negative = [], []
            panel_order = rng.sample(range(len(packet)), 4)
            for a, b in zip(panel_order[::2], panel_order[1::2]):
                x = off_start(packet[a], slot_width, template.splash, rng)
                y = off_start(packet[b], slot_width, template.reality, rng)
                placements.append(((a, x), (b, y)))
                positive.extend(((a, x, head + g1), (b, y, g2 + tail)))
                negative.extend(((a, x, head + n1), (b, y, n2 + n_tail)))
            mates = (fill(packet, positive, inventory, rng), fill(packet, negative, inventory, rng))
            grades = []
            for index, mate in enumerate(mates):
                for panel, row_sizes in zip(mate, widths):
                    replay.rebuild_physical(panel.body, row_sizes)
                prepared = prepare(mate, template)
                _, _, _, left, right = prepared[slot_width - 2]
                for left_home, right_home in placements:
                    (l, hp) = next((p, pr) for p, pr in left if (p.panel, p.start) == left_home)
                    raw = next(p for p in blocks(mate, slot_width, False, len(template.reality), free=True)
                               if (p.panel, p.start) == right_home)
                    rp = profile(raw.text, template.reality)
                    stage, _, arms = check(l, raw, hp, rp, template, audit=True)
                    if index == 0:
                        assert stage == "hit" and arm in arms
                    else:
                        assert stage == expect_negative, (template, arm, slot_width, stage)
                settings, _ = scan_prepared(prepared, template)
                info = settings[f"{template.key}_{arm}_{slot_width}"]
                assert index or info["disjoint"] >= 2
                grades.append(info)
            rows.append({"template": template.key, "arm": arm, "width": slot_width, "mates": grades,
                         "alternate_anchors": placements, "negative_stage": expect_negative})
    return rows


def main():
    start = perf_counter()
    packet, csv_rows = load_csv()
    widths = replay.audit_carriers(packet, csv_rows)
    controls = control_pairs(packet, widths)
    announced, geometry = {}, {}
    preparations = {template.key: prepare(packet, template, widths) for template in TEMPLATES}
    for template in TEMPLATES:
        setting, census = scan_prepared(preparations[template.key], template, detail=True, audit=True)
        announced.update(setting)
        geometry[template.key] = census
    eye_score = max(values["disjoint"] for values in announced.values())
    nulls = {}
    for family, seed in NULL_SEEDS.items():
        scores = Counter()
        trials = Random(seed)
        for _ in range(N_NULL):
            rng = Random(trials.getrandbits(64))
            if family == "euler":
                surrogate = tuple(Panel(euler_reorder(p.body, rng, protected=PREFIX), p.starts) for p in packet)
            value = 0
            for template in TEMPLATES:
                if family == "euler":
                    setting, _ = scan_prepared(prepare(surrogate, template), template)
                else:
                    new_splash, smap = randomize(template.splash, rng)
                    new_reality, rmap = randomize(template.reality, rng)
                    decoy = Template(template.key, new_splash, new_reality, template.separator)
                    setting, _ = scan_prepared(preparations[template.key], decoy, relabeling=(smap, rmap))
                value = max(value, *(v["disjoint"] for v in setting.values()))
            scores[value] += 1
        nulls[family] = {"scores": scores, "tail_numerator": 1 + sum(n for k, n in scores.items() if k >= eye_score),
                         "tail_denominator": N_NULL + 1}
    receipt = {"eye_score": eye_score, "eye": announced, "geometry": geometry, "controls": controls,
               "nulls": nulls, "seconds": perf_counter() - start}
    write_json("free_starts.json", receipt)
    print(json.dumps({k: receipt[k] for k in ("eye_score", "nulls", "seconds")}, indent=2))


if __name__ == "__main__":
    main()
