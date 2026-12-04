"""Short free-origin contradictions and a repaired-copy sensitivity check."""

import json
import time
from collections import defaultdict

from origins import apply_origins, group_score, origins_menu, project, record_facts, summarize_rows
from repaired import archived_coordinates, physical
from replay import ATLAS, NAMES, OUT, PERIODS, eye_records, physical_bodies, sha, utc


def eligible_rows(rows, pupils):
    distinct = {}
    for name, a, b in rows:
        if pupils[a[0]][a[1]][-1] == pupils[b[0]][b[1]][-1] == 0:
            distinct.setdefault((a, b), (name, a, b))
    return list(distinct.values())


def conflicts(facts, level):
    known = defaultdict(list)
    for i, (p, x, q, y) in enumerate(facts):
        if p == q and x != y:
            yield (i,)
        if level == 3 and p != q:
            # Canonicalize phase-pair direction; both forward and reverse
            # uniqueness are then necessary for the same partial bijection.
            if p > q:
                p, x, q, y = q, y, p, x
            for j, a, b in known[p, q]:
                if (a == x) != (b == y):
                    yield (j, i)
            known[p, q].append((i, x, y))


def in_both(row, repaired):
    return tuple(sorted(row[1:])) in repaired


def certificate(frames, pupils, rows, repaired, bodies, period, level):
    started = time.monotonic()
    inputs = project(record_facts(frames, [row[1:] for row in rows]), period)
    items = defaultdict(int)
    number = period ** (len(bodies) - 1)
    for i, origin in enumerate(origins_menu(bodies, period)):
        for conflict in conflicts(apply_origins(inputs, period, origin), level):
            items[conflict] |= 1 << i
    all_origins = (1 << number) - 1

    def covers(selected_edges):
        result = 0
        for witness, eliminated in items.items():
            if selected_edges.issuperset(witness):
                result |= eliminated
        return result == all_origins

    selected = set(range(len(inputs)))
    assert covers(selected)
    for i in range(len(inputs)):
        candidate = selected - {i}
        if covers(candidate):
            selected = candidate
    release_witnesses = {}
    edges = [inputs[i] for i in sorted(selected)]
    for origin in origins_menu(bodies, period):
        algebra = apply_origins(edges, period, origin)
        assert group_score(algebra)[0] < level
        for slot, i in enumerate(sorted(selected)):
            if i in release_witnesses:
                continue
            if group_score(algebra[:slot] + algebra[slot + 1:])[0] >= level:
                release_witnesses[i] = {NAMES[b]: o for b, o in origin.items()}
        if time.monotonic() - started > 180:
            raise TimeoutError("certificate verification exceeded 180 seconds")
    assert release_witnesses.keys() == selected
    physical_rows = []
    for i in sorted(selected):
        name, a, b = rows[i]
        physical_rows.append({"atlas_leg": name, "points": [physical(frames, pupils, cell) for cell in (a, b)],
                              "in_repaired_catalogue": in_both(rows[i], repaired),
                              "satisfying_origin_after_withdrawal": release_witnesses[i]})
    return {"exhausted_origins": number, "primitive_conflict_sets": len(items), "certificate_edges": physical_rows,
            "certificate_size": len(physical_rows), "survive_repair": sum(r["in_repaired_catalogue"] for r in physical_rows),
            "seconds": time.monotonic() - started}


def main():
    started, tick = utc(), time.monotonic()
    frames, pupils = physical_bodies()
    records = eye_records()
    raw_legs = defaultdict(list)
    for name, a, b in records:
        raw_legs[name].append((a, b))
    _, repaired_rows, _ = archived_coordinates(raw_legs, list(map(len, frames)))
    repaired_edges = {tuple(sorted((a, b))) for _, a, b in repaired_rows}
    bodies = sorted({panel for _, a, b in records for panel, _ in (a, b)})
    raw_center = eligible_rows(records, pupils)
    periods = {p: certificate(frames, pupils, raw_center, repaired_edges, bodies, p, level)
               for p, level in ((3, 1), (5, 3))}
    repaired_center = eligible_rows(repaired_rows, pupils)
    repaired_facts = record_facts(frames, [row[1:] for row in repaired_center])
    repaired = {p: summarize_rows(repaired_facts, bodies, p) for p in PERIODS}
    output = {"started": started, "original_atlas_sha256": sha(ATLAS), "raw_atlas_certificates": periods,
              "repaired_both_center_pairs": len(repaired_center), "repaired_relaxed_chart": repaired,
              "finished": utc(), "seconds": time.monotonic() - tick}
    (OUT / "certificates.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({"sizes": {p: row["certificate_size"] for p, row in periods.items()},
                      "repaired": {p: row["compatible"] for p, row in repaired.items()},
                      "seconds": output["seconds"]}))


if __name__ == "__main__":
    main()
