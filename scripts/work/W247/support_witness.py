"""Build replayable conditional-null positives using the observed mask and multisets."""

import json
from collections import Counter
from time import perf_counter

import replay
from exact_support import histogram, legal
from screen import OUT, PANELS, CAP, packet_score, write_json


class CapReached(RuntimeError):
    pass


def continuations(counts, previous, right):
    ordinary_counts = [count for label, count in counts.items() if label != right]
    size = max(ordinary_counts, default=0)
    ordinary = histogram(ordinary_counts, size)
    return legal(ordinary, counts[previous] if previous != right else 0, counts[right], previous == right)


def build_witness(head, block, previous):
    """Produce one legal lexicographic completion of a fixed suffix partition."""
    counts = Counter(block)
    needs = Counter(head)
    first = head[0]
    order = sorted(needs, key=lambda x: (-needs[x], x != first, x))
    nodes = 0

    def allocate(index, available, remaining, chart):
        nonlocal nodes
        nodes += 1
        if nodes > CAP:
            raise CapReached("count-supported witness exceeded the chart node cap")
        if index == len(order):
            target = chart[first]
            return (chart.copy(), remaining.copy()) if continuations(remaining, previous, target) else None
        source = order[index]
        tail_needs = [needs[symbol] for symbol in order[index + 1:]]
        for target in sorted(available):
            if counts[target] < needs[source]:
                continue
            after = available - {target}
            strengths = sorted((counts[label] for label in after), reverse=True)
            if len(strengths) < len(tail_needs) or any(a < b for a, b in zip(strengths, tail_needs)):
                continue
            chart[source] = target
            remaining[target] -= needs[source]
            solution = allocate(index + 1, after, remaining, chart)
            if solution is not None:
                return solution
            remaining[target] += needs[source]
            del chart[source]
        return None

    allocation = allocate(0, set(counts), counts.copy(), {})
    assert allocation is not None
    chart, remainder = allocation
    exact_suffix = [chart[label] for label in head]
    next_label = exact_suffix[0]
    prefix = []
    for _ in range(sum(remainder.values())):
        for label in sorted(remainder):
            if remainder[label] == 0 or label == previous:
                continue
            remainder[label] -= 1
            if continuations(remainder, label, next_label):
                prefix.append(label)
                previous = label
                break
            remainder[label] += 1
        else:
            raise RuntimeError("Positive count had no legal continuation")
    return prefix + exact_suffix, chart, nodes


def main():
    start = perf_counter()
    exact = json.loads((OUT / "exact_eyes.json").read_text(encoding="utf-8"))["panels"]
    eyes, physical = replay.physical()
    source_rows = replay.corpus.load()
    _, masks, menus, plans = replay.atlas_geometry()
    surrogate = [row.copy() for row in eyes]
    entries = []
    for i, name in enumerate(PANELS):
        if name not in exact:
            continue
        widths = [item["width"] for item in exact[name]["widths"] if item["full_shape_numerator"]]
        if not widths:
            continue
        w = min(widths)
        body = eyes[i]
        tail_start = plans[i][-1][0]
        prefix = body[:w]
        try:
            trial, chart, nodes = build_witness(prefix, body[tail_start:], body[tail_start - 1])
        except CapReached as error:
            write_json(OUT / "support_witness.json", dict(status="unknown", reason=str(error), entries=entries))
            return
        surrogate[i][tail_start:] = trial
        planted = surrogate[i]
        assert [chart[x] for x in prefix] == trial[-w:]
        assert len(set(chart.values())) == len(chart)
        assert replay.no_double(planted) and Counter(body[tail_start:]) == Counter(trial)
        assert all(planted[cell] == body[cell] for cell in masks[i] | set(range(24)))
        assert Counter(planted[-34:]) == Counter(body[-34:])
        source = source_rows[replay.corpus.NAMES[i]]
        rows = [row.copy() for row in source["rows"]]
        for value, tile in zip(trial, physical[i][tail_start:]):
            digits = (value // 25, value // 5 % 5, value % 5)
            for (r, c), digit in zip(tile["coordinates"], digits):
                rows[r][c] = digit
        rebuilt = [tile["value"] for tile in replay.corpus.triangles(rows)]
        assert rebuilt[1:] == planted and rebuilt[0] == source["values"][0]
        profiles = replay.audit_profile(planted, menus[i])
        witnessed = [entry["width"] for entry in profiles if entry["qualifies"]]
        assert w in witnessed
        entries.append(dict(panel=name, nominated_width=w, checked_widths=witnessed, terminal_start=tail_start,
                            trial_terminal=trial, class_chart=sorted(chart.items()), chart_nodes=nodes,
                            physical_replay=True))
    profiles = [replay.audit_profile(row, menu) for row, menu in zip(surrogate, menus)]
    score, longest = packet_score(profiles)
    assert len(entries) == score[0] == 3
    result = dict(entries=entries, score=score, longest=longest, status="passed", seconds=perf_counter() - start)
    write_json(OUT / "support_witness.json", result)
    print(dict(score=score, chart_nodes=[row["chart_nodes"] for row in entries], seconds=result["seconds"]))


if __name__ == "__main__":
    main()
