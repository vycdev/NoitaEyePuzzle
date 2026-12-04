"""Describe censored endpoints and certify conflicts among frozen atlas cells."""

from itertools import combinations
from time import perf_counter

import replay
from screen import OUT, PANELS, qualifies, repeats, signature, write_json


def first_chart_conflict(head, tail, slots):
    forward, inverse = {}, {}
    for i in slots:
        left, right = head[i], tail[i]
        conflicting = []
        if left in forward and forward[left][0] != right:
            conflicting.append(forward[left][1])
        if right in inverse and inverse[right][0] != left:
            conflicting.append(inverse[right][1])
        if conflicting:
            return [min(conflicting), i]
        forward.setdefault(left, (right, i))
        inverse.setdefault(right, (left, i))
    return None


def pair_conflicts(head, tail, slots):
    return [(x, y) for x, y in combinations(slots, 2) if (head[x] == head[y]) != (tail[x] == tail[y])]


def detail(body, width, mask, physical):
    start = len(body) - width
    h, t = body[:width], body[start:]
    all_slots = list(range(width))
    fixed_slots = [i for i in all_slots if start + i in mask]
    assert fixed_slots
    observed = signature(h) == signature(t)
    observed_conflicts = pair_conflicts(h, t, all_slots)
    assert observed == (not observed_conflicts)
    repeats_in_head = repeats(signature(h))
    fixed_conflict = first_chart_conflict(h, t, fixed_slots)
    fixed_conflicts = pair_conflicts(h, t, fixed_slots)
    early = min(fixed_conflicts, default=None, key=lambda pair: pair[::-1])
    assert fixed_conflict == (list(early) if early else None)
    obstruction = None
    if fixed_conflict:
        h1, h2 = fixed_conflict
        t1, t2 = start + h1, start + h2
        obstruction = dict(head=[h1, h2], tail=[t1, t2], head_values=[body[h1], body[h2]],
                           tail_values=[body[t1], body[t2]],
                           physical_coordinates=[physical[i]["coordinates"] for i in (h1, h2, t1, t2)])
    return dict(width=width, fixed_tail_slots=len(fixed_slots), observed_exact=observed,
                rich_head=qualifies(repeats_in_head), rich_border=observed and qualifies(repeats_in_head),
                observed_conflict_count=len(observed_conflicts), fixed_conflict_count=len(fixed_conflicts),
                first_fixed_obstruction=obstruction)


def main():
    begun = perf_counter()
    bodies, physicals = replay.physical()
    _, masks, menus, _ = replay.atlas_geometry()
    rows = {panel: [detail(body, width, mask, physical) for width in range(12, 35) if width not in menu]
            for panel, body, physical, mask, menu in zip(PANELS, bodies, physicals, masks, menus)}
    all_rows = [entry for entries in rows.values() for entry in entries]
    assert len(all_rows) == 111
    result = dict(widths=len(all_rows), observed_exact=sum(entry["observed_exact"] for entry in all_rows),
                  observed_rich=sum(entry["rich_border"] for entry in all_rows),
                  fixed_conflicts=sum(bool(entry["fixed_conflict_count"]) for entry in all_rows),
                  rich_heads=sum(entry["rich_head"] for entry in all_rows),
                  rich_with_fixed_conflicts=sum(entry["rich_head"] and bool(entry["fixed_conflict_count"])
                                                for entry in all_rows),
                  endpoint_pair_checks=sum(entry["width"] * (entry["width"] - 1) // 2 +
                                           entry["fixed_tail_slots"] * (entry["fixed_tail_slots"] - 1) // 2
                                           for entry in all_rows),
                  seconds=perf_counter() - begun, panels=rows)
    write_json(OUT / "censored.json", result)
    print({k: v for k, v in result.items() if k != "panels"})


if __name__ == "__main__":
    main()
