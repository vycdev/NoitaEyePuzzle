"""Check whether fixed clock phases retain four genuinely predicted cells per request."""

from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from string import ascii_uppercase
from time import perf_counter

from scripts.work.W249.clipped import with_boundary_collapse
from scripts.work.W249.free_placement import ciphertext_draw
from scripts.work.W249.replay import physical_corpus
from scripts.work.W249.screen import (FORKS, OUT, PANELS, append_fill, csv_corpus, double_positions,
                                      first_difference, injective_bindings, source_templates, templates)


@dataclass(frozen=True, order=True)
class Config:
    form: str
    fork: int
    width: int
    period: int


@dataclass(frozen=True, order=True)
class Placement:
    config: Config
    a: int
    b: int


def earliest_training_width(template, period):
    """For each predicted cell use the closest matching source position before the fork."""
    reversed_prefix = template.prefix[::-1]
    nearest = {}
    for distance, c in enumerate(reversed_prefix, 1):
        nearest.setdefault((-distance % period, c), distance)
    widths = []
    for suffix in template.arms:
        possible = sorted(nearest[(i % period, c)] for i, c in enumerate(suffix) if (i % period, c) in nearest)
        if len(possible) < 4:
            return None
        widths.append(possible[3])
    return max(widths)


def independent_training_width(template, period):
    needs = []
    width = len(template.prefix)
    for suffix in template.arms:
        dependencies = []
        for i, c in enumerate(suffix):
            for j in range(width + i - period, -1, -period):
                if j < width and template.prefix[j] == c:
                    dependencies.append(width - j)
                    break
        if len(dependencies) < 4:
            return None
        needs.append(sorted(dependencies)[3])
    return max(needs)


def planned(variants):
    configs = {}
    for template in variants:
        max_period = len(template.prefix) + max(map(len, template.arms)) - 1
        for period in range(1, max_period + 1):
            minimum = earliest_training_width(template, period)
            assert minimum == independent_training_width(template, period)
            if minimum is None:
                continue
            for fork in FORKS:
                for width in range(minimum, min(fork, len(template.prefix)) + 1):
                    config = Config(template.spacing, fork, width, period)
                    head = tuple((t % period, c) for t, c in enumerate(template.prefix[-width:], fork - width))
                    arms = tuple(tuple((t % period, c) for t, c in enumerate(text, fork)) for text in template.arms)
                    configs[config] = (head, arms)
    return configs


def label_cells(keys, ciphertext):
    return tuple((key, (key[0], glyph)) for key, glyph in zip(keys, ciphertext))


def disagree(cells):
    """Conflict of required equality, or of required distinctness, within any phase."""
    return any((plain == other) != (glyph == peer) for (plain, glyph), (other, peer) in combinations(cells, 2))


def score_hits(hits, independent=False):
    groups = defaultdict(list)
    for slot, cells in sorted(hits.items()):
        groups[slot.config.form, slot.config.period].append((slot, cells))
    best = ()
    for group in groups.values():
        for size in range(max(1, len(best)), min(4, len(group)) + 1):
            for selected in combinations(group, size):
                panels = {p for slot, _ in selected for p in (slot.a, slot.b)}
                if len(panels) != 2 * size:
                    continue
                cells = tuple({v for _, data in selected for v in data})
                if (disagree(cells) if independent else injective_bindings(cells) is None):
                    continue
                candidate = tuple(slot for slot, _ in selected)
                if size > len(best) or candidate < best:
                    best = candidate
    return best


def scans(bodies, variants, physical=None):
    configs = planned(variants)
    other = bodies if physical is None else physical
    forks = defaultdict(list)
    for i, j in combinations(range(len(bodies)), 2):
        depth = first_difference(bodies[i], bodies[j])
        assert depth == next((t for t in range(min(len(other[i]), len(other[j]))) if other[i][t] != other[j][t]), None)
        if depth in FORKS:
            forks[depth].extend(((i, j), (j, i)))
    stats = defaultdict(Counter)
    hits = {}
    replay_hits = {}
    for config, (head, arms) in configs.items():
        f, width = config.fork, config.width
        for pair in forks[f]:
            if any(f + len(keys) > len(bodies[panel]) for keys, panel in zip(arms, pair)):
                continue
            primary_head = label_cells(head, bodies[pair[0]][f - width:f])
            replay_head = label_cells(head, other[pair[1]][f - width:f])
            prefix = injective_bindings(primary_head)
            assert (prefix is None) == disagree(replay_head)
            counter = stats[config.period]
            if prefix is None:
                counter["prefix_conflict"] += 1
                continue

            legs = tuple(cell for keys, panel in zip(arms, pair) for cell in label_cells(keys, bodies[panel][f:f + len(keys)]))
            other_legs = tuple(cell for keys, panel in zip(arms, pair) for cell in label_cells(keys, other[panel][f:f + len(keys)]))
            forecast_miss = any(letter in prefix and prefix[letter] != glyph for letter, glyph in legs)
            replay_miss = any(key == other_key and value != observed for key, value in replay_head
                              for other_key, observed in other_legs)
            assert forecast_miss == replay_miss
            if forecast_miss:
                counter["forecast_mismatch"] += 1
                continue

            slot = Placement(config, *pair)
            accepted = injective_bindings(primary_head + legs) is not None
            accepted_replay = not disagree(replay_head + other_legs)
            assert accepted == accepted_replay
            if not accepted:
                counter["extension_conflict"] += 1
                continue
            counter["hit"] += 1
            hits[slot] = frozenset(primary_head + legs)
            replay_hits[slot] = frozenset(replay_head + other_legs)
    assert hits == replay_hits
    selected = score_hits(hits)
    assert selected == score_hits(replay_hits, independent=True)
    return stats, hits, selected


def practice(variants):
    rng = random.Random(202612048249)
    alphabet = ascii_uppercase + " "
    configs = planned(variants)
    outcomes = []
    for template in variants:
        for fork in (20, 24):
            compatible = sorted(c for c in configs if c.form == template.spacing and c.fork == fork
                                and c.width == len(template.prefix) and c.period > 1)
            assert compatible
            for case in range(4):
                config = compatible[case % len(compatible)]
                head, arms = configs[config]
                palette = rng.sample(range(83), 83)
                pool = palette[48:]
                for _ in range(256):
                    charts = [dict(zip(alphabet, rng.sample(palette[:48], len(alphabet))))
                              for _ in range(config.period)]
                    encoded = tuple(tuple(charts[p][c] for p, c in head + arm) for arm in arms)
                    if not any(double_positions(leg) for leg in encoded):
                        break
                else:
                    raise RuntimeError("Stopped at phase practice draw limit")
                inverse = [{v: c for c, v in chart.items()} for chart in charts]
                for polar, text in zip(encoded, arms):
                    assert "".join(inverse[p][v] for (p, _), v in zip(head + text, polar)) == template.prefix + "".join(c for _, c in text)
                placement = rng.sample(range(9), 4)
                width = len(head)
                start = fork - width
                pad = append_fill(rng, (pool[9],), pool, start)
                packet = [append_fill(rng, (pool[i],), pool, 64) for i in range(9)]
                for index, panel in enumerate(placement):
                    packet[panel] = append_fill(rng, pad + encoded[index % 2], pool, 64)
                    assert not double_positions(packet[panel])
                _, good, _ = scans(tuple(packet), variants)
                truth = score_hits({slot: data for slot, data in good.items() if slot.config == config})
                assert len(truth) == 2
                change = rng.choice([i for i, key in enumerate(arms[1]) if key in head and i > 0])
                t = fork + change
                damaged_panel = placement[-1]
                raw = packet[damaged_panel]
                fault = next(v for v in pool if v not in raw[t - 1:t + 2])
                packet[damaged_panel] = raw[:t] + (fault,) + raw[t + 1:]
                assert not double_positions(packet[damaged_panel])
                _, corrupt, _ = scans(tuple(packet), variants)
                damaged = score_hits({slot: data for slot, data in corrupt.items() if slot.config == config})
                assert len(damaged) == 1
                outcomes.append({**config.__dict__, "true_pairs": len(truth), "fault_pairs": len(damaged)})
    return outcomes


def describe(slot):
    return {**slot.config.__dict__, "a_panel": PANELS[slot.a], "b_panel": PANELS[slot.b]}


def main():
    begin = perf_counter()
    original, _ = source_templates()
    variants = with_boundary_collapse(original)
    practice_receipt = practice(variants)
    records = csv_corpus()
    bodies = tuple(tuple(int(r["value"]) for r in panel[1:]) for panel in records)
    other = tuple(tuple(r["value"] for r in panel[1:]) for panel in physical_corpus(records))
    stats, hits, selection = scans(bodies, variants, physical=other)
    null_begin = perf_counter()
    primary = json.loads(OUT.read_text(encoding="utf-8"))
    clock_rng = random.Random(202612045249)
    labels = sorted({v for row in bodies for v in row})
    null = {"source": [], "clock": []}
    b = json.loads(OUT.with_name("free_placement.json").read_text(encoding="utf-8"))
    for row, check in zip(primary["joint_null"]["draws"], b["clock_null"]):
        if perf_counter() - null_begin > 1200:
            break
        shuffled = templates(tuple(original[0].prefix + text for text in row["suffixes"]))
        by_period, _, selected = scans(bodies, with_boundary_collapse(shuffled), physical=other)
        null["source"].append({"score": len(selected), "trials": sum(sum(values.values()) for values in by_period.values())})
        changed, proposals = ciphertext_draw(bodies, labels, clock_rng)
        assert proposals == check["proposals"]
        by_period, _, selected = scans(changed, variants)
        null["clock"].append({"score": len(selected), "trials": sum(sum(values.values()) for values in by_period.values())})
    tail = {k: ([1 + sum(r["score"] >= len(selection) for r in group), 400] if len(group) == 399 else None)
            for k, group in null.items()}
    result = {"controls": practice_receipt, "results_by_period": stats, "hits": [describe(s) for s in sorted(hits)],
              "selected": [describe(s) for s in selection], "nulls": null, "tails": tail,
              "source_coverage": {v.spacing: {p: earliest_training_width(v, p) for p in
                                             range(1, len(v.prefix) + max(map(len, v.arms))) } for v in variants},
              "total_seconds": perf_counter() - begin}
    OUT.with_name("phase_forecasts.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stats": stats, "selected": len(selection), "tails": tail, "seconds": result["total_seconds"]}))


if __name__ == "__main__":
    main()
