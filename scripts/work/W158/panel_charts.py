"""Find the minimum chart reuse needed after allowing chart changes by panel."""

import resource
from collections import Counter
from time import process_time

from scripts.work.W158.axis_menu import ALL, LAYOUTS, Layout, count_bits, diagonal_tables
from scripts.work.W158.pam5 import NAMES, RULES, read_csv, require, write_json


def exact_supports(panels):
    classes = {0: ALL}
    for i, supported in enumerate(panels):
        next_classes = {}
        for group, mask in classes.items():
            present = mask & supported
            absent = mask & (ALL ^ supported)
            if present:
                next_classes[group | (1 << i)] = present
            if absent:
                next_classes[group] = absent
        classes = next_classes
    return classes


def accumulate_support(bodies):
    tables = diagonal_tables()
    counts = [Counter() for _ in RULES]
    representatives = [{}, {}]
    for indices in LAYOUTS:
        layout = Layout(indices, tables)
        bodies_pass = [layout.full(body) for body in bodies]
        for rule, panel_masks in enumerate(zip(*bodies_pass)):
            for support, charts in exact_supports(panel_masks).items():
                counts[rule][support] += 8 * count_bits(charts)
                axes = layout.first_chart(charts)
                previous = representatives[rule].get(support)
                representatives[rule][support] = axes if previous is None else min(axes, previous)
    require(all(sum(row.values()) == 120 ** 3 for row in counts), "Wrong chart census")
    return counts, representatives


def minimum_cover(support, n):
    all_panels = (1 << n) - 1
    paths = {0: ()}
    for ready in range(all_panels):
        if ready not in paths:
            continue
        for bitmap in support:
            extended = ready | bitmap
            if extended == ready:
                continue
            trial = paths[ready] + (bitmap,)
            if extended not in paths or (len(trial), trial) < (len(paths[extended]), paths[extended]):
                paths[extended] = trial
    return paths.get(all_panels)


def contiguous_cover(support, n):
    paths = {0: ()}
    for left in range(n):
        if left not in paths:
            continue
        for right in range(left + 1, n + 1):
            required = (1 << right) - (1 << left)
            chosen = next((bitmap for bitmap in support if bitmap & required == required), None)
            if chosen is None:
                break
            trial = paths[left] + ((left, right, chosen),)
            if right not in paths or (len(trial), trial) < (len(paths[right]), paths[right]):
                paths[right] = trial
    return paths.get(n)


def chosen_for_group(support, mask):
    return next((row for row in support if mask & row == mask), None)


def panels_named(mask):
    return [name for i, name in enumerate(NAMES) if mask & (1 << i)]


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (900, 901))
    start = process_time()
    bodies = read_csv()
    counts, witnesses = accumulate_support(bodies)
    results = {}
    for rule, rule_name in enumerate(RULES):
        support = sorted(counts[rule])
        used = minimum_cover(support, len(NAMES))
        runs = contiguous_cover(support, len(NAMES))
        split = [sum(1 << i for i, panel in enumerate(NAMES) if panel.startswith(side))
                 for side in ("east", "west")]
        results[rule_name] = {
            "support_rows": [[mask, counts[rule][mask], witnesses[rule][mask]] for mask in support],
            "minimum_distinct_charts": None if used is None else len(used),
            "minimum_contiguous_runs": None if runs is None else len(runs),
            "uncovered_panels": [name for i, name in enumerate(NAMES)
                                 if not any(mask & (1 << i) for mask in support)],
            "separate_side_charts": [chosen_for_group(support, subset) for subset in split],
            "cover": None if used is None else [
                {"support": mask, "panels": panels_named(mask), "axes": witnesses[rule][mask]}
                for mask in used],
            "contiguous_runs": None if runs is None else [
                {"panel_slice": [i, j], "support": mask, "axes": witnesses[rule][mask]}
                for i, j, mask in runs],
        }
    write_json("panel_charts.json", {
        "results": results, "cpu_seconds": process_time() - start,
    })
    for name, result in results.items():
        print(name, "distinct", result["minimum_distinct_charts"], "contiguous",
              result["minimum_contiguous_runs"], "side masks", result["separate_side_charts"])


if __name__ == "__main__":
    main()
