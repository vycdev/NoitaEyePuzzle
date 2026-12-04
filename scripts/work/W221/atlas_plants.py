"""Nine-body supplied-source positives preserving all registered core partitions."""

import json
from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter

import audit
import clock
import geometry
import packet
import screen

MOD = 83
CONSTANT = ("constant", 0)


def build_body(text, anchor, old, intervals):
    start, stop = anchor + text.start, anchor + text.stop
    targets = set(range(start, stop))
    for a, b in intervals:
        targets.update(range(a, b))
    assert min(targets) >= 24
    nodes = [("cell", t) for t in sorted(targets)]
    letters = [("letter", l) for l in sorted(set(text.full))]
    equality, inequality = [], []
    for a, b in intervals:
        first = {}
        for t in range(a, b):
            earlier = first.setdefault(old[t], t)
            if t != earlier:
                equality.append((("cell", earlier), ("cell", t), 0))
        inequality.extend((("cell", x), 0, ("cell", y), 0, "core_collision")
                          for x, y in combinations(first.values(), 2))
    for rel, letter in enumerate(text.full, text.start):
        equality.append((("letter", letter), ("cell", anchor + rel), rel))
    inequality.extend((x, 0, y, 0, "letter_collision") for x, y in combinations(letters, 2))
    for t in range(len(old) - 1):
        if t in targets or t + 1 in targets:
            terms = [(("cell", cell), 0) if cell in targets else (CONSTANT, old[cell]) for cell in (t, t + 1)]
            inequality.append((*terms[0], *terms[1], "double_collision"))

    status, names, branches = geometry.solve([CONSTANT] + nodes + letters, equality, inequality, MOD, geometry.BRANCH_CAP)
    case = dict(status=status, branches=branches)
    if status != "feasible":
        return case
    rotation = -names[CONSTANT]
    body = tuple((names["cell", t] + rotation) % MOD if t in targets else old[t] for t in range(len(old)))
    chart = {l: (names["letter", l] + rotation) % MOD for _, l in letters}
    assert len(set(chart.values())) == len(chart)
    assert all(x != y for x, y in zip(body, body[1:]))
    assert all(body[t] == old[t] for t in range(len(old)) if t not in targets)
    for a, b in intervals:
        assert audit.canonical(body[a:b]) == audit.canonical(old[a:b])
    case.update(body=body, chart=chart, changed=sum(x != y for x, y in zip(body, old)))
    return case


def main():
    started = perf_counter()
    rows, bodies, physical = audit.load_frames()
    source, _ = screen.load_sources({})
    words = audit.source_words(audit.load_json(audit.OUT / "primary.json"))
    menu = tuple(clock.atlas_sites(rows, False))
    sites = {(site.identifier, site.offset): site for site in menu}
    local = audit.load_json(audit.OUT / "geometry.json")["arms"]["original"]["details"]
    intervals = defaultdict(set)
    for pair in rows.values():
        for panel, a, b in pair:
            intervals[panel].add((a, b))

    cache, case_status, graded, cases = {}, Counter(), [], []
    for selection in packet.all_options(local, sites):
        legs = [(panel, anchor, version) for row, offset, order in selection
                for (panel, anchor), version in zip(sites[row, offset].legs, order)]
        for panel, anchor, version in legs:
            key = (panel, anchor, version)
            if key not in cache:
                cache[key] = build_body(source[version], anchor, bodies[panel], sorted(intervals[panel]))
        statuses = [cache[leg]["status"] for leg in legs]
        cases.append(dict(selection=selection, statuses=statuses))
        if any(s not in ("feasible", "capped") for s in statuses):
            case_status["structurally_impossible"] += 1
        elif "capped" in statuses:
            case_status["unknown"] += 1
        else:
            case_status["feasible"] += 1
            if len(graded) == 8:
                continue
            carrier = {**bodies, **{leg[0]: cache[leg]["body"] for leg in legs}}
            assert all(carrier[panel][:24] == body[:24] for panel, body in bodies.items())
            for pair in rows.values():
                for panel, a, b in pair:
                    assert audit.canonical(carrier[panel][a:b]) == audit.canonical(bodies[panel][a:b])
            physical_cells = packet.physical_replay(carrier, physical)
            supplied = 0
            for panel, anchor, version in legs:
                text = source[version]
                chart = cache[panel, anchor, version]["chart"]
                inverse = {glyph: letter for letter, glyph in chart.items()}
                read = []
                for rel in range(text.start, text.stop):
                    _, digits, value = physical_cells[panel][anchor + rel + audit.TRIM]
                    assert audit.base5(value) == digits
                    read.append(inverse[(int("".join(map(str, digits)), 5) - rel) % MOD])
                assert "".join(read) == text.full
                supplied += len(read)
            grade = packet.grade_menu(source, words, menu, selection, carrier, physical_cells)
            grade["supplied_physical_cells"] = supplied
            grade["changed_body_cells"] = {leg[0]: cache[leg]["changed"] for leg in legs}
            grade["body_sequences"] = {panel: carrier[panel] for panel, _, _ in legs}
            graded.append(grade)
    result = {"case_status": case_status, "cases": cases,
              "unique_leg_status": Counter(c["status"] for c in cache.values()),
              "max_branches": max(c["branches"] for c in cache.values()), "graded": graded,
              "seconds": perf_counter() - started}
    (audit.OUT / "atlas_plants.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(json.dumps({"case_status": case_status, "leg_status": result["unique_leg_status"],
                      "grades": [(row["score"], row["tail"]) for row in graded], "seconds": result["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
