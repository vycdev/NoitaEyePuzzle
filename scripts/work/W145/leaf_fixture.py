"""Find a terminal-glyph coordinate swap with a legal common key in each chart."""

from collections import Counter
from time import process_time

from followup import base_key, fresh_plants, plant_metadata
from prepare import glyph_trace, inverse
from screen import budget_for
from settings import GENERATED, ORDER, corrected_chart, digest, write_json
from solver import Orthomorphism, SearchLimit

LENGTH = 44
DOSES = (28, 36)
CPU_LIMIT = 120
LIMITS = (.3, 0, 60_000, 0)


def no_double(path):
    return all(s != t for s, t in zip(path, path[1:]))


def observed(trails, sources, chart, depth):
    return [
        ((rank - chart[s]) % ORDER, (chart[t] - chart[s]) % ORDER)
        for trail, source in zip(trails, sources)
        for s, rank, t in zip(trail[:depth], source["ranks"], trail[1:depth + 1])
    ]


def after_relabel(trails, first, second):
    matching = {first: second, second: first}
    return [[matching.get(glyph, glyph) for glyph in trail] for trail in trails]


def replay(chart, theta, names, reset):
    glyph_of = inverse(chart)
    path = [reset]
    for b in names:
        s = chart[path[-1]]
        t = (s + theta[(b - s) % ORDER]) % ORDER
        path.append(glyph_of[t])
    return path


def construct(plant, first_three, dose, deadline):
    counts = Counter()
    ordinary_key = base_key(plant)
    base_ranks = plant.sources[-1]["ranks"]
    observed_siblings = observed(first_three, plant.sources[:3], plant.chart, dose)
    external = inverse(plant.chart)
    for reset in plant.rng(f"dose/{dose}/reset-order").sample(range(ORDER), ORDER):
        if process_time() >= deadline:
            counts["fixture_cap"] += 1
            break
        fourth = glyph_trace(plant.table, reset, base_ranks)
        if not no_double(fourth):
            continue
        trails = first_three + [fourth]
        glyphs = [g for trail in trails for g in trail[:dose + 1]]
        terminal = fourth[dose]
        if glyphs.count(terminal) != 1:
            continue
        rows = observed_siblings + observed([fourth], plant.sources[3:], plant.chart, dose)
        target_d, target_y = rows[-1]
        partial = dict(rows[:-1])
        assert all(ordinary_key[d] == y for d, y in rows)
        if target_d in partial:
            continue
        counts["terminal_resets"] += 1
        used_y = set(partial.values())
        used_z = {(y - d) % ORDER for d, y in partial.items()}
        unavailable = set(glyphs)
        unseen = sorted(set(range(ORDER)) - unavailable)
        smallest = unseen[0]
        trial_rank = plant.rng(f"dose/{dose}/reset/{reset}/unseen-coordinates")
        choices = trial_rank.sample([plant.chart[g] for g in unseen], len(unseen))
        for target in choices:
            source_rank = plant.chart[fourth[dose - 1]]
            delta = (target - source_rank) % ORDER
            if delta in used_y or (delta - target_d) % ORDER in used_z:
                counts["occupied_projection"] += 1
                continue
            counts["completion_attempts"] += 1
            table = Orthomorphism(ORDER, partial | {target_d: delta})
            try:
                key = table.complete(budget_for(deadline, LIMITS))
            except SearchLimit:
                counts["completion_cap"] += 1
                if process_time() >= deadline:
                    break
                continue
            if key is None:
                counts["completion_refuted"] += 1
                continue
            actual_unseen = external[target]
            reported_chart = corrected_chart(plant.chart, (smallest, actual_unseen))
            physical = after_relabel(trails, smallest, actual_unseen)
            assert all(a[:dose + 1] == b[:dose + 1] for a, b in zip(trails, physical))
            correction = [terminal, smallest]
            alternate = corrected_chart(reported_chart, correction)
            other_paths = [replay(alternate, key, src["ranks"], raw[0])
                           for src, raw in zip(plant.sources, physical)]
            assert all(a[:dose + 1] == b[:dose + 1] for a, b in zip(physical, other_paths))
            if not all(no_double(path) for path in other_paths):
                counts["completion_has_double"] += 1
                continue
            counts["construction_found"] += 1
            return {
                "reported_chart": reported_chart, "second_chart": alternate, "second_key": key,
                "fault_pair": correction, "base_paths": physical, "alternative_paths": other_paths,
                "target_difference": target_d, "old_increment": target_y, "new_increment": delta,
            }, dict(counts)
    return None, dict(counts)


def main():
    start = process_time()
    packets, truth, books = {}, {}, {}
    missing = []
    previous = ["main", "depth", "close", "edit", "atlas", "alias", "query"]
    for plant, checksum in fresh_plants("leaf", LENGTH, previous):
        books[plant.language] = checksum
        first_three = [plant.trace(i, f"reset/{i}")[0] for i in range(3)]
        for dose in DOSES:
            built, counts = construct(plant, first_three, dose, start + CPU_LIMIT)
            if built is None:
                missing.append({"language": plant.language, "case": plant.case, "dose": dose, "counts": counts})
                continue
            label = plant.label(f"dose/{dose}/packet")
            paths = built["base_paths"]
            windows = [{"glyphs": trail[:dose + 1], "names": source["names"][:dose + 8]}
                       for trail, source in zip(paths, plant.sources)]
            packets[label] = {"chart": built["reported_chart"], "windows": windows}
            truth[label] = {
                **plant_metadata(plant, paths), **built, "dose": dose, "counts": counts,
                "chart": built["reported_chart"], "fault": [],
            }
    omitted = {"books": books, "cases": truth, "missing": missing}
    public = {"packets": packets, "commitment": digest(omitted)}
    write_json(GENERATED / "leaf_public.json", public)
    write_json(GENERATED / "leaf_omitted.json", omitted)
    print(f"{len(packets)} pairs, {len(missing)} misses, public {digest(public)}, "
          f"omitted {public['commitment']}, fixture {process_time() - start:.3f} CPU s")


if __name__ == "__main__":
    main()
