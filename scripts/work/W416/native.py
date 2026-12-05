"""Finite chart compatibility conditional on native row and triangle state."""

from __future__ import annotations

import csv
import json
import random
from collections import Counter, defaultdict
from time import perf_counter

from scripts.work.W416 import phase, release, release_replay
from scripts.work.W416 import replay as audit
from scripts.work.W416 import screen as run

STATES = ("row", "row_and_direction")
CONTROL_SEED = 41620261210


def csv_states():
    states = {p: [] for p in run.PANELS.values()}
    with run.CSV.open(encoding="utf-8", newline="") as handle:
        for record in csv.DictReader(handle):
            if record["index"] != "0":
                states[run.PANELS[record["message"]]].append((int(record["row_pair"]), int(record["type"] == "down")))
    return states


def state(raw_state, mode):
    return raw_state if mode == "row_and_direction" else raw_state[:1]


def bind(tokens, ranks, states):
    forward, inverse = {}, {}
    injective = deterministic = len(tokens)
    for i, (token, rank, phase) in enumerate(zip(tokens, ranks, states)):
        if forward.get((phase, token), rank) != rank:
            deterministic = min(deterministic, i)
            injective = min(injective, i)
        if inverse.get((phase, rank), token) != token:
            injective = min(injective, i)
        forward.setdefault((phase, token), rank)
        inverse.setdefault((phase, rank), token)
    return injective, deterministic


def verify(tokens, ranks, states):
    sections = defaultdict(list)
    for i, group in enumerate(states):
        sections[group].append(i)
    forward_only = injective = len(tokens)
    for cells in sections.values():
        for j, later in enumerate(cells):
            for earlier in cells[:j]:
                token_equal = tokens[later] == tokens[earlier]
                rank_equal = ranks[later] == ranks[earlier]
                if token_equal and not rank_equal:
                    forward_only = min(forward_only, later)
                if token_equal != rank_equal:
                    injective = min(injective, later)
    return injective, forward_only


def partition_groups(tokens, ranks, states):
    numbered = [(group, token) for group, token in zip(states, tokens)]
    physical = [(group, rank) for group, rank in zip(states, ranks)]
    return [numbered.index(item) for item in numbered] == [physical.index(item) for item in physical]


def full_cells(verse, spans, states, mode, relative=None):
    rows = []
    first_row, first_direction = states[spans[0][0]][spans[0][1]]
    for (p, start, stop), line in zip(spans, verse):
        cells = []
        for i, token in zip(range(start, stop), line):
            row, triangle = states[p][i]
            if relative is not None:
                row -= first_row
                if relative == "align_start":
                    triangle ^= first_direction
            cells.append((p, i, token, state((row, triangle), mode)))
        rows.append(cells)
    return rows


def line_fit(lines, bodies):
    cells = sum(lines, [])
    groups = [group for _, _, _, group in cells]
    observed = [bodies[p][index] for p, index, _, _ in cells]
    tokens = [token for _, _, token, _ in cells]
    binding = tuple(n == len(tokens) for n in bind(tokens, observed, groups))
    assert binding == tuple(n == len(tokens) for n in verify(tokens, observed, groups))
    assert binding[0] == partition_groups(tokens, observed, groups)
    return binding


def forecasts(spans, source, states, mode, alignment):
    lines = [full_cells(verse, leg, states, mode, alignment) for verse, leg in zip(source, spans)]
    teachers = [{(token, phase) for _, _, token, phase in sum(local[:2], [])} for local in lines]
    tiers = []
    for local, own in zip(lines, teachers):
        tiers.append([sum((token, phase) in choices for _, _, token, phase in local[2])
                      for choices in (own, set.union(*teachers))])
    return tiers


def census(book_forms, geometries, raw, states):
    first_rows = []
    full = []
    aggregates = {}
    for spelling, source in book_forms.items():
        for mode in STATES:
            counts = Counter()
            for book, verse in enumerate(source):
                line = verse[0]
                for panel, ranks in raw.items():
                    for start in range(len(ranks) + 1 - len(line)):
                        body = ranks[start:start + len(line)]
                        phases = [state(value, mode) for value in states[panel][start:start + len(line)]]
                        exact, loose = bind(line, body, phases)
                        assert (exact, loose) == verify(line, body, phases)
                        first_rows.append([spelling, mode, book, panel, start, exact, loose])
                        counts[f"first{book}_scan"] += 1
                        counts[f"first{book}_injective"] += exact == len(line)
                        counts[f"first{book}_deterministic"] += loose == len(line)
            for key, spans in geometries:
                lines = [full_cells(verse, leg, states, mode) for verse, leg in zip(source, spans)]
                independent_teacher = tuple(line_fit(leg[:2], raw) for leg in lines)
                independent_full = tuple(line_fit(leg, raw) for leg in lines)
                for label, i in (("injective", 0), ("deterministic", 1)):
                    teacher = all(data[i] for data in independent_teacher)
                    passes = all(data[i] for data in independent_full)
                    counts[f"both_teachers_{label}"] += teacher
                    counts[f"both_full_{label}"] += passes
                    if passes:
                        capacity = {alignment: forecasts(spans, source, states, mode, alignment)
                                    for alignment in ("absolute_direction", "align_start")}
                        full.append([spelling, mode, label, key, capacity])
            aggregates[spelling, mode] = dict(counts)
    return first_rows, full, {"/".join(key): value for key, value in aggregates.items()}


def build_controls(geometries, source, lengths, states):
    rng = random.Random(CONTROL_SEED)
    controls = []
    for law in STATES:
        designs = []
        for key, spans in geometries:
            lines = [full_cells(book, leg, states, law) for book, leg in zip(source, spans)]
            striped = [cell for leg in lines for cell in sum(leg, [])]
            by_token = defaultdict(set)
            repetitions = []
            for p, i, token, group in striped:
                if group in by_token[p, token]:
                    repetitions.append((p, i))
                by_token[p, token].add(group)
            if repetitions and any(len({g[0] for g in groups}) > 1 for groups in by_token.values()):
                designs.append((key, lines, repetitions))
        assert designs
        rng.shuffle(designs)
        for key, lines, repetitions in designs[:24]:
            for _ in range(1000):
                pinned = {(p, 0): 66 for p in lengths}
                for leg in lines:
                    grouped = defaultdict(set)
                    for _, _, token, group in sum(leg, []):
                        grouped[group].add(token)
                    charts = {g: dict(zip(sorted(tokens), rng.sample(range(run.RANKS), len(tokens))))
                              for g, tokens in grouped.items()}
                    for p, i, token, group in sum(leg, []):
                        rank = charts[group][token]
                        assert (p, i) not in pinned or pinned[p, i] == rank
                        pinned[p, i] = rank
                if not any(pinned.get((p, i + 1)) == rank for (p, i), rank in pinned.items()):
                    break
            else:
                raise ValueError(f"No valid no-double row-chart control at {key}")
            bodies = {}
            for panel, length in lengths.items():
                values = []
                for i in range(length):
                    if (panel, i) in pinned:
                        values.append(pinned[panel, i])
                    else:
                        excluded = {values[-1], pinned.get((panel, i + 1))}
                        values.append(rng.choice([rank for rank in range(run.RANKS) if rank not in excluded]))
                bodies[panel] = values
            assert all(a != b for line in bodies.values() for a, b in zip(line, line[1:]))
            assert all(line_fit(leg, bodies) == (True, True) for leg in lines)
            panel, index = rng.choice(repetitions)
            before = bodies[panel][index]
            avoid = set(bodies[panel][index - 1:index + 2])
            after = rng.choice([rank for rank in range(run.RANKS) if rank not in avoid])
            bodies[panel][index] = after
            assert not all(line_fit(leg, bodies)[1] for leg in lines)
            controls.append({"law": law, "key": key, "mutation": [panel, index, before, after]})
    assert len(controls) == 48
    return controls


def main():
    before = perf_counter()
    _, original = run.read_verse()
    alternate, _ = release.alternate_verse()
    raw, physical, seams = audit.reconstruct()
    states = csv_states()
    assert states == {p: [(coords[0][0] // 2, coords[0][0] % 2) for coords in triangles]
                      for p, triangles in physical.items()}
    atlas = list(audit.atlas_rows(raw))
    plan = phase.geometries(list(release.geometry_index(alternate, run.read_atlas(), raw, seams)))
    solo, linked, _, independent = release_replay.solo_table(alternate, raw, seams, atlas)
    independent_plan = []
    for passage, reverse, left, right in linked:
        for a in left:
            for b in right:
                positions = solo[a], solo[b]
                if audit.occupied((positions[0],), physical).isdisjoint(audit.occupied((positions[1],), physical)):
                    independent_plan.append(((passage, reverse, a[2], b[2], a[3], b[3]), positions))
    assert plan == sorted(independent_plan) and len(plan) == independent == 2955
    first_rows, full, counts = census({"strict": original, "apostrophe": alternate}, plan, raw, states)
    controls = build_controls(plan, alternate, {p: len(r) for p, r in raw.items()}, states)
    result = {"paired_geometry_size": len(plan), "counts": counts, "first_rows": first_rows, "full": full,
              "controls": controls, "runtime_seconds": perf_counter() - before}
    run.write_json(run.RESULTS / "NATIVE.json", result)
    print(json.dumps({key: value for key, value in result.items() if key not in ("first_rows", "controls", "full")},
                     indent=2))


if __name__ == "__main__":
    main()
