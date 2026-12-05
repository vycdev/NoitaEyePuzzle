"""Exact bounded erasure costs for W410 without selecting a chart or text."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product
import json
from random import Random
from time import perf_counter

import erasure_oracle
import replay
from controls import controls_iter, grade_at_anchor
from free_starts import N_NULL, NULL_SEEDS, TEMPLATES, Template, randomize
from screen import (ARMS, PANELS, PREFIX, WIDTHS, Block, Panel, blocks, check_packet, euler_reorder,
                    load_csv, matching, no_doubles, pattern, write_json)

LIMIT = 4
REQUIRED = 8
CONTROL_SEED = 20261203460


@dataclass(frozen=True)
class Obligation:
    counts: dict
    conflicts: int


def counts_for(wire, text):
    counts = defaultdict(Counter)
    for glyph, letter in zip(wire, text):
        counts[glyph][letter] += 1
    conflicts = len(wire) - sum(max(row.values()) for row in counts.values())
    return Obligation(counts, conflicts)


def rename_obligations(obligation, mapping):
    return Obligation({g: {mapping[c]: n for c, n in rows.items()} for g, rows in obligation.counts.items()},
                      obligation.conflicts)


def component_groups(left, right, hcounts, tcounts):
    parents = {}

    def root(glyph):
        while glyph in parents:
            glyph = parents[glyph]
        return glyph

    gap = set(left) | set(right)
    for a, b in zip(left, right):
        x, y = root(a), root(b)
        if x != y:
            parents[x] = y
    groups = defaultdict(list)
    for glyph in hcounts.keys() | tcounts.keys() | gap:
        groups[root(glyph)].append(glyph)
    return groups, gap


def least_erasure(left, right, head, tail, separator="", limit=LIMIT, required=REQUIRED):
    if head.conflicts + tail.conflicts > limit:
        return None
    hcounts, tcounts = head.counts, tail.counts
    if sum(max((n for name, n in tcounts[g].items() if name in hcounts[g]), default=0)
           for g in hcounts.keys() & tcounts.keys()) < required:
        return None
    groups, gap = component_groups(left.slot, right.slot, hcounts, tcounts)
    state = {0: 0}
    empty = {}
    for group in groups.values():
        members = [(hcounts.get(g, empty), tcounts.get(g, empty)) for g in group]
        total = sum(sum(h.values()) + sum(t.values()) for h, t in members)
        candidates = set().union(*(h.keys() | t.keys() for h, t in members))
        if gap.intersection(group):
            candidates.discard(separator)
        options = {total: 0}
        for name in candidates:
            kept = sum(h.get(name, 0) + t.get(name, 0) for h, t in members)
            forecasts = sum(t.get(name, 0) for h, t in members if name in h)
            erase = total - kept
            options[erase] = max(forecasts, options.get(erase, 0))
        after = {}
        for (used, forecasts), (erase, gain) in product(state.items(), options.items()):
            if used + erase <= limit:
                current = after.get(used + erase, 0)
                after[used + erase] = max(current, min(required, forecasts + gain))
        if not after:
            return None
        state = after
    return min((used for used, n in state.items() if n >= required), default=None)


def setup(packet, template):
    @lru_cache(None)
    def count_window(wire, text):
        return counts_for(wire, text)

    return tuple(
        (width,
         [(b, count_window(b.text, template.splash))
          for b in blocks(packet, width, True, len(template.splash), free=True)],
         [(b, count_window(b.text, template.reality))
          for b in blocks(packet, width, False, len(template.reality), free=True)])
        for width in WIDTHS
    )


def unary_minima(items, packet):
    return {
        label: {
            "free": min(o.conflicts for block, o in items if block.panel == i),
            "anchored": min(o.conflicts for block, o in items
                            if block.panel == i and block.start in packet[i].starts),
        }
        for i, label in enumerate(PANELS)
    }


def shape_index(left, right):
    literal, repeated = defaultdict(list), defaultdict(list)
    for row in right:
        block, _ = row
        literal[block.slot].append(row)
        if len(set(block.slot)) < len(block.slot):
            repeated[pattern(block.slot)].append(row)
    for head, oh in left:
        for tail, ot in literal[head.slot]:
            if head.panel != tail.panel:
                yield "literal", head, tail, oh, ot
        if len(set(head.slot)) < len(head.slot):
            for tail, ot in repeated[pattern(head.slot)]:
                if head.panel != tail.panel:
                    yield "pattern", head, tail, oh, ot


def verify_shape_index(left, right, indexed):
    direct = set()
    for (a, _), (b, _) in product(left, right):
        if a.panel == b.panel:
            continue
        direct.update((arm, a.panel, a.start, b.panel, b.start) for arm in replay.gap_kinds(a.slot, b.slot))
    assert direct == indexed


def joint_witness(pairs, template):
    for (a, b, e), (c, d, f) in combinations(pairs, 2):
        if len({a.panel, b.panel, c.panel, d.panel}) < 4:
            continue
        if erasure_oracle.possible([(a, b), (c, d)], template, (LIMIT, LIMIT)):
            return [describe_pair(a, b, e), describe_pair(c, d, f)]
    return None


def describe_pair(x, y, cost):
    return {"splash": [PANELS[x.panel], x.start], "reality": [PANELS[y.panel], y.start],
            "erasure_cost": cost}


def run_template(prepared, packet, template, audit=False, relabeling=None):
    results, details = {}, {}
    for width, left, right in prepared:
        stages = {arm: Counter() for arm in ARMS}
        shape_ids = set()
        candidates = {arm: [] for arm in ARMS}
        for arm, a, b, oh, ot in shape_index(left, right):
            if audit:
                shape_ids.add((arm, a.panel, a.start, b.panel, b.start))
            stages[arm]["shape"] += 1
            if oh.conflicts + ot.conflicts > LIMIT:
                continue
            stages[arm]["under_unary_bound"] += 1
            oh1, ot1 = (oh, ot) if relabeling is None else (
                rename_obligations(oh, relabeling[0]), rename_obligations(ot, relabeling[1]))
            found = least_erasure(a, b, oh1, ot1, template.separator)
            if audit:
                assert found == erasure_oracle.least(a, b, template), (template.key, width, a, b)
            if found is not None:
                candidates[arm].append((a, b, found))
        if audit:
            verify_shape_index(left, right, shape_ids)
            for block, obligations, text in (
                *((b, o, template.splash) for b, o in left),
                *((b, o, template.reality) for b, o in right),
            ):
                alternative = sum(block.text.count(g) - max(
                    sum(gg == g and ll == letter for gg, ll in zip(block.text, text))
                    for letter in set(text)) for g in set(block.text))
                assert alternative == obligations.conflicts
            details[width] = {"splash": unary_minima(left, packet), "reality": unary_minima(right, packet)}
        for arm, pairs in candidates.items():
            decisions = []
            for budget in range(LIMIT + 1):
                edges = {(a.panel, b.panel) for a, b, used in pairs if used <= budget}
                decisions.append(matching(edges))
                if audit:
                    assert decisions[-1] == replay.brute_disjoint(edges)
            info = {"matching": decisions, "accepted_costs": dict(Counter(c for _, _, c in pairs))}
            if audit:
                info["census"] = dict(stages[arm])
                info["examples"] = [describe_pair(*triple) for triple in pairs[:20]]
                info["joint_witness"] = joint_witness(pairs, template) if decisions[-1] >= 2 else None
            results[f"{template.key}_{arm}_{width}"] = info
    return results, details


def score(settings):
    best = max(max(row["matching"]) for row in settings.values())
    if not best:
        return (0, 0)
    return best, -min(row["matching"].index(best) for row in settings.values() if best in row["matching"])


def corrupt_plate(mate, plants, width, count):
    inventory = Counter(glyph for panel in mate for glyph in panel.body)
    tapes = [list(panel.body) for panel in mate]
    for plant in plants:
        a, b, _ = grade_at_anchor(mate, plant, width)
        seen = dict(zip(a.text, TEMPLATES[0].splash))
        reserve = set(seen) - set(a.slot + b.slot)
        start = b.start + width
        corrupted = 0
        for i, (glyph, name) in enumerate(zip(b.text, TEMPLATES[0].reality)):
            if corrupted == count:
                break
            if glyph in seen or inventory[glyph] < 2:
                continue
            cell = start + i
            wire = tapes[b.panel]
            adjacent = {wire[j] for j in (cell - 1, cell + 1) if j < len(wire)}
            replacements = sorted(g for g in reserve - adjacent if seen[g] != name)
            if replacements:
                replacement = replacements[0]
                wire[cell] = replacement
                inventory[glyph] -= 1
                inventory[replacement] += 1
                reserve.remove(replacement)
                corrupted += 1
        assert corrupted == count
    return tuple(Panel(tuple(wire), panel.starts) for wire, panel in zip(tapes, mate))


def plant_controls(packet, row_widths):
    joined = TEMPLATES[0]
    rows = []
    for case, _, width, _, plants, _, mates, _ in controls_iter(packet, seed=CONTROL_SEED, count=25):
        count = case % 5
        tested = corrupt_plate(mates[0], plants, width, count)
        check_packet(tested)
        for panel, widths in zip(tested, row_widths):
            replay.rebuild_physical(panel.body, widths)
        for plant in plants:
            left, right, _ = grade_at_anchor(tested, plant, width)
            h = counts_for(left.text, joined.splash)
            t = counts_for(right.text, joined.reality)
            assert least_erasure(left, right, h, t) == erasure_oracle.least(left, right, joined) == count
        rows.append({"width": width, "expected_cost": count, "verified_pairs": 2})
    return rows


def tiny_controls():
    rng = Random(CONTROL_SEED + 1)
    results = Counter()
    for trial in range(24):
        width = WIDTHS[trial % 3]
        a, b = [tuple(rng.randrange(6) for _ in range(rng.randrange(2, 6))) for _ in range(2)]
        if trial % 2:
            ag, bg = [tuple(rng.randrange(6) for _ in range(width)) for _ in range(2)]
        else:
            ag, bg = tuple(range(width)), tuple(range(1, width + 1))
        left, right = Block(0, 1, a, ag), Block(1, 1, b, bg)
        alphabet = "ABC_" if trial % 2 else "ABC"
        x, y = ["".join(rng.choices(alphabet, k=len(data))) for data in (a, b)]
        template = Template("tiny", x, y, "_" if trial % 2 else "")
        requirement = trial % 4
        expected = erasure_oracle.exhaustive_subset(left, right, template, LIMIT, requirement)
        alternate = erasure_oracle.least(left, right, template, LIMIT, requirement)
        produced = least_erasure(left, right, counts_for(a, x), counts_for(b, y), template.separator,
                                 required=requirement)
        assert expected == alternate == produced
        results[str(expected)] += 1
    for width in WIDTHS:
        left = Block(0, 1, tuple(range(7)), tuple(range(8, 8 + width)))
        right = Block(1, 1, tuple(range(8)), left.slot)
        template = Template("short", "ABCDEFG", "ABCDEFGH")
        assert erasure_oracle.least(left, right, template) is None
        assert least_erasure(left, right, counts_for(left.text, template.splash),
                            counts_for(right.text, template.reality)) is None
    return results


def main():
    start = perf_counter()
    packet, csv_rows = load_csv()
    row_widths = replay.audit_carriers(packet, csv_rows)
    controls = plant_controls(packet, row_widths)
    tiny = tiny_controls()
    prepared = {template.key: setup(packet, template) for template in TEMPLATES}
    recovered, unary = {}, {}
    for template in TEMPLATES:
        settings, minima = run_template(prepared[template.key], packet, template, audit=True)
        recovered.update(settings)
        unary[template.key] = minima
    eye_score = score(recovered)
    nulls = {}
    for family, seed in NULL_SEEDS.items():
        scores = Counter()
        trials = Random(seed)
        for _ in range(N_NULL):
            rng = Random(trials.getrandbits(64))
            if family == "euler":
                surrogate = tuple(Panel(euler_reorder(p.body, rng, protected=PREFIX), p.starts) for p in packet)
            joint = {}
            for template in TEMPLATES:
                if family == "euler":
                    setting, _ = run_template(setup(surrogate, template), surrogate, template)
                else:
                    new_splash, smap = randomize(template.splash, rng)
                    new_reality, rmap = randomize(template.reality, rng)
                    decoy = Template(template.key, new_splash, new_reality, template.separator)
                    setting, _ = run_template(prepared[template.key], packet, decoy, relabeling=(smap, rmap))
                joint.update(setting)
            scores[score(joint)] += 1
        nulls[family] = {"scores": {str(k): v for k, v in scores.items()},
                         "tail_numerator": 1 + sum(n for k, n in scores.items() if k >= eye_score),
                         "tail_denominator": N_NULL + 1}
    receipt = {"eye_score": eye_score, "eye": recovered, "unary": unary, "nulls": nulls, "controls": controls,
               "tiny": tiny, "seconds": perf_counter() - start}
    write_json("erasures.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("eye_score", "nulls", "tiny", "seconds")}, indent=2))


if __name__ == "__main__":
    main()
