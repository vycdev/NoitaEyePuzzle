#!/usr/bin/env python3
"""Independent raw-pupil, mask, eligibility and score verification for W324."""

import argparse
import csv
import hashlib
import json
import random
import re
import subprocess
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W324"
GENERATED = ROOT / "generated/work_W324"
DATA = ROOT / "data/derived"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
ORDER = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
INDEX = {p: i for i, p in enumerate(ORDER)}
SPLIT = {"train": ORDER[:4], "hold": ORDER[4:]}
LONG = {p: ("east" if p[0] == "E" else "west") + p[1:] for p in ORDER}
CORE_PATTERN = r"^\| P\d\d \| (\w+) \[(\d+),(\d+)\) / (\w+) \[(\d+),(\d+)\)"
SIDES = (0, 1, 2, 3, 4, 5, 6, 7, 12, 13, 14, 15, 16, 17, 18, 19)
# The raw row parity and column residue identify a pupil's triangle and slot.
ROLE = (((0, 0), (0, 1), (1, 2)), ((0, 2), (1, 1), (1, 0)))


def stamp():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def serialized(x):
    return json.loads(json.dumps(x))


def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def number(ds):
    return int("".join(map(str, ds)), 5)


def pupil_addresses(rows):
    triangles = defaultdict(dict)
    for r, row in enumerate(rows):
        for c in range(len(row)):
            face, role = ROLE[r % 2][c % 3]
            key = (r // 2, c // 3, face)
            assert role not in triangles[key]
            triangles[key][role] = (r, c)
    assert all(len(triangle) == 3 for triangle in triangles.values())
    output = [(pair, face, tuple(columns[k] for k in range(3)))
              for (pair, _, face), columns in sorted(triangles.items())]
    assert 3 * len(output) == sum(map(len, rows))
    return output


def pupils(rows, shape, raw_index):
    return tuple(int(rows[r][c]) for r, c in shape[raw_index][2])


def matching(edges):
    edges = {frozenset(edge) for edge in edges}

    @lru_cache(None)
    def rec(remaining):
        if not remaining:
            return 0
        a, *rest = remaining
        return max([rec(tuple(rest))] + [
            1 + rec(tuple(x for x in rest if x != b))
            for b in rest if frozenset((a, b)) in edges
        ])

    return rec(tuple(sorted(set().union(*edges))))


def audit_counts(sites, report):
    pair_counts = Counter("-".join((a[0], b[0])) for a, b in sites)
    edges = [tuple(x.split("-")) for x in pair_counts]
    assert report["count"] == sum(pair_counts.values())
    assert report["pair_counts"] == dict(pair_counts)
    assert report["matching"] == matching(edges)
    witness = report["matching_witness"]
    assert len({panel for edge in witness for panel in edge}) == 2 * len(witness)
    assert len(witness) == report["matching"] and all(tuple(e) in edges for e in witness)


def geometry(shapes, masks):
    starts, admissible, widths = {}, {}, {}
    for p, shape in shapes.items():
        widths[p] = Counter(row for row, _, _ in shape)
        cumulative = 0
        starts[p], admissible[p] = [], []
        for width in widths[p].values():
            native_start = cumulative - 1
            cumulative += width
            if native_start < 0 or native_start in masks[p]:
                continue
            starts[p].append(native_start)
            if set(range(native_start, native_start + 20)) <= set(range(len(shape) - 1)) - masks[p]:
                admissible[p].append(native_start)
    menu = {split: [(a, b, sa, sb)
                   for a in panels for b in panels if INDEX[a] < INDEX[b]
                   for sa in admissible[a] for sb in admissible[b]]
            for split, panels in SPLIT.items()}
    return starts, admissible, widths, menu


def compared(placement, offsets):
    a, b, sa, sb = placement
    for i in offsets:
        yield (a, sa + i), (b, sb + i)


def blanket(menu):
    return {cell for options in menu.values() for entry in options
            for pair in compared(entry, SIDES) for cell in pair}


def registration(menu, available):
    registered = {"train": {}, "hold": {}}
    for split, options in menu.items():
        for tract in options:
            cells = list(compared(tract, SIDES))
            x, y = zip(*[(available[a], available[b]) for a, b in cells])
            if not all((x[i] == x[j]) == (y[i] == y[j]) for i, j in combinations(range(16), 2)):
                continue
            if len({x[i] for i, j in combinations(range(16), 2) if x[i] == x[j]}) >= 2:
                registered[split][tract] = tuple(zip(x, y))
    return registered


def raw_sites(registered, excluded, available):
    sites = {}
    for split, charts in registered.items():
        sites[split] = []
        for tract, examples in charts.items():
            for a, b in compared(tract, (8, 9, 10, 11)):
                chosen = [y for x, y in examples if a not in excluded and b not in excluded
                          and x == available[a]]
                if chosen:
                    assert len(set(chosen)) == 1
                    sites[split].append((a, b, chosen[0]))
    return sites


def unique_sites(raw):
    final = {}
    for split, entries in raw.items():
        used, retained = [], []
        for a, b, y in entries:
            if a not in used and b not in used:
                retained.append((a, b, y))
                used.extend((a, b))
        final[split] = retained
    return final


def difference(predicted, observed):
    if sum(x != y for x, y in zip(predicted, observed)) == 1:
        return next((i, x, y) for i, (x, y) in enumerate(zip(predicted, observed)) if x != y)
    return None


def direction_draw(rng):
    maps = {}
    for name in ORDER:
        coords = []
        for _ in range(3):
            values = list(range(5))
            rng.shuffle(values)
            coords.append(values)
        maps[name] = coords

    def change(p, triple):
        return tuple(maps[p][i][v] for i, v in enumerate(triple))

    return change


def tally(sites, labels, alter=lambda p, t: t):
    events = defaultdict(list)
    for split, items in sites.items():
        for a, b, predicted in items:
            p = b[0]
            before, after = alter(p, predicted), alter(p, labels[b])
            events[split].append((a, b, number(before), number(after), difference(before, after)))
    scored = [c for *_, c in events["train"] if c is not None]
    counts = Counter(scored)
    rule = sorted(counts, key=lambda x: (-counts[x], x))[0] if counts else None
    hits = [(a, b) for a, b, _, _, c in events["hold"] if rule is not None and rule == c]
    edges = {(a[0], b[0]) for a, b in hits}
    hold_edges = {(a[0], b[0]) for a, b, _ in sites["hold"]}
    support = len(sites["hold"]) >= 8 and matching(hold_edges) >= 2 and bool(sites["train"])
    statistic = len(hits) if support and matching(edges) >= 2 else 0
    return rule, statistic, dict(events), sorted(counts.items()), hits


def audit_score(report, registered, excluded, available):
    proposed = raw_sites(registered, excluded, available)
    retained = unique_sites(proposed)
    observed = report["observed"]
    for tag, sites in (("raw", proposed), ("support", retained)):
        for split, items in sites.items():
            audit_counts(((a, b) for a, b, _ in items), observed[tag][split])
    maps = [(tract, sorted({(number(x), number(y)) for x, y in examples}))
            for charts in registered.values() for tract, examples in charts.items()]
    assert serialized(maps) == observed["charts"]
    rule, score, events, counts, hits = tally(retained, available)
    assert (serialized(rule), score) == (observed["rule"], observed["score"])
    assert serialized(events) == observed["observations"]
    assert serialized(counts) == observed["training_counts"]
    assert serialized(hits) == observed["hits"]
    rng = random.Random(report["null"]["seed"])
    # Independent route: each panel transform is bijective, so registrations,
    # membership and the unique physical ordering stay fixed. Only target names
    # in the prediction and observation need the null's target-panel transform.
    draws = [tally(retained, available, direction_draw(rng))[:2] for _ in range(399)]
    assert digest(draws) == report["null"]["digest"]
    assert serialized(Counter(n for _, n in draws)) == report["null"]["histogram"]
    numerator = 1 + sum(n >= score for _, n in draws)
    assert numerator == report["null"]["numerator"]
    assert report["call"] == (score > 0 and numerator <= 20)
    return retained, events


def eye():
    started, tick = stamp(), perf_counter()
    receipt = json.loads((RESULTS / "eye_registration.json").read_text())
    grade = json.loads((RESULTS / "eyes.json").read_text())
    assert grade["registration_digest"] == digest(receipt["registration"])
    corpus = json.loads((DATA / "messages.json").read_text())["messages"]
    rows = {p: corpus[LONG[p]]["rows"] for p in ORDER}
    shapes = {p: pupil_addresses(rows[p]) for p in ORDER}
    by_name = {v: k for k, v in LONG.items()}
    with (DATA / "trigrams.csv").open(newline="") as stream:
        numeric = {(by_name[r["message"]], int(r["index"])): r for r in csv.DictReader(stream)}
    for p, shape in shapes.items():
        message = corpus[LONG[p]]
        for i, (pair, face, corners) in enumerate(shape):
            archived = message["trigrams"][i]
            tabular = numeric[p, i]
            assert archived["index"] == i and serialized(corners) == archived["coordinates"]
            assert pair == archived["row_pair"] == int(tabular["row_pair"])
            assert archived["type"] == tabular["type"] == ("up", "down")[face]

    masks = {p: set(range(24)) for p in ORDER}
    core_points = set()
    atlas = re.findall(CORE_PATTERN, ATLAS.read_text(), re.M)
    assert len(atlas) == 18

    def read_label(cell):
        p, index = cell
        i = index + 1
        decoded = pupils(rows[p], shapes[p], i)
        source = corpus[LONG[p]]
        archived = source["trigrams"][i]
        tabular = numeric[p, i]
        assert list(decoded) == archived["digits"] and decoded == tuple(map(int, tabular["digits_base5"]))
        assert number(decoded) == source["values"][i] == archived["value"] == int(tabular["value"])
        return decoded

    for a, sa, ea, b, sb, eb in atlas:
        legs = [(p, range(int(s), int(e))) for p, s, e in ((a, sa, ea), (b, sb, eb))]
        for p, loc in legs:
            masks[p].update(loc)
            core_points.update((p, i) for i in loc)
            for endpoint in (loc[0], loc[-1]):
                group = shapes[p][endpoint + 1][0]
                masks[p].update(i for i, (row, _, _) in enumerate(shapes[p][1:]) if row == group)
        x, y = ([read_label((p, j)) for j in loc] for p, loc in legs)
        assert len(x) == len(y)
        assert all((x[i] == x[j]) == (y[i] == y[j]) for i, j in combinations(range(len(x)), 2))
    starts, admissible, widths, menu = geometry(shapes, masks)
    for p in ORDER:
        primary = receipt["geometry"]["layout"][p]
        assert primary == {"body_length": len(shapes[p]) - 1, "mask": sorted(masks[p]),
                           "unmasked_starts": starts[p], "starts": admissible[p],
                           "native_widths": list(widths[p].values())}
    assert receipt["geometry"]["menus"] == serialized(menu)
    excluded = blanket(menu)
    assert receipt["geometry"]["shoulder_cells"] == len(excluded)
    available = {cell: read_label(cell) for cell in excluded}
    charts = registration(menu, available)
    assert receipt["registration"]["registered"] == serialized({k: list(v) for k, v in charts.items()})
    sizes = [(tract, len({x for x, _ in pair}), len({y for _, y in pair}))
             for scopes in charts.values() for tract, pair in scopes.items()]
    assert receipt["registration"]["chart_members_by_first_occurrence"] == serialized(sizes)
    for group, catalogue, section in (("positional", menu, "geometry"),
                                       ("registration", charts, "registration")):
        for split, entries in catalogue.items():
            gap_counts = [pair for tract in entries for pair in compared(tract, range(8, 12))]
            audit_counts(gap_counts, receipt[section][f"all_gap_{group}_ceiling"][split])
            audit_counts((pair for pair in gap_counts if not set(pair) & excluded),
                         receipt[section][f"sealed_gap_{group}_ceiling"][split])

    if grade["source_gap_identities_admitted"]:
        source_cells = {a for records in charts.values() for tract in records
                        for a, b in compared(tract, range(8, 12)) if not {a, b} & excluded}
        assert len(source_cells) == grade["source_gap_identities_admitted"]
        available.update({cell: read_label(cell) for cell in source_cells})
        proposed = raw_sites(charts, excluded, available)
        retained = unique_sites(proposed)
        for tag, sites in (("raw", proposed), ("retained", retained)):
            for split, items in sites.items():
                audit_counts(((a, b) for a, b, _ in items), grade["floor"][tag][split])
        if grade["score"] is not None:
            target_cells = {b for records in charts.values() for tract in records
                            for a, b in compared(tract, range(8, 12)) if not {a, b} & excluded}
            assert len(target_cells) == grade["target_gap_identities_admitted"]
            available.update({cell: read_label(cell) for cell in target_cells})
            audit_score(grade["score"], charts, excluded, available)
        else:
            assert grade["target_gap_identities_admitted"] == 0
    else:
        bound = receipt["registration"]["sealed_gap_registration_ceiling"]
        assert bound["train"]["count"] == 0 or bound["hold"]["count"] < 8 or bound["hold"]["matching"] < 2
        assert grade["score"] is None and grade["target_gap_identities_admitted"] == 0

    result = {"verified": True, "started_utc": started, "finished_utc": stamp(),
              "wall_seconds": perf_counter() - tick, "core_cells_crosschecked": len(core_points),
              "triangles_addressed": sum(map(len, shapes.values())), "registered_charts": len(sizes),
              "shoulder_cells_crosschecked": len(excluded),
              "registration_digest": grade["registration_digest"],
              "source_gap_identities_admitted": grade["source_gap_identities_admitted"],
              "target_gap_identities_admitted": grade["target_gap_identities_admitted"]}
    (RESULTS / "eye_replay.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


def plants():
    started, tick = stamp(), perf_counter()
    packets = json.loads((GENERATED / "packets.json").read_text())
    truth = json.loads((GENERATED / "answers.json").read_text())
    sealed = json.loads((GENERATED / "scored.json").read_text())
    receipt = json.loads((RESULTS / "plants.json").read_text())
    assert digest(packets) == receipt["input_digest"] and digest(sealed) == receipt["sealed_score_digest"]
    positive, false_calls, ncoords = 0, 0, 0
    triangles = 0
    for case, pair in packets.items():
        reference = {}
        rng = random.Random(3242000 + int(case))
        for arm in ("continuation", "roles"):
            rows = pair[arm]
            shapes = {p: pupil_addresses(positions) for p, positions in rows.items()}
            masks = {p: set(range(len(shape) - 1)) - set(range(47, 67)) for p, shape in shapes.items()}
            _, admitted, widths, menu = geometry(shapes, masks)
            assert all(starts == [47] for starts in admitted.values())
            assert all(list(w.values()) == [24, 24, 24] for w in widths.values())
            triangles += sum(map(len, shapes.values()))
            available = {}
            for p in ORDER:
                values = [pupils(rows[p], shapes[p], i) for i in range(len(shapes[p]))]
                assert values[0] == (2, 3, 1) and len(values) == 72
                assert all(a != b for a, b in zip(values[1:], values[2:]))
                available.update({(p, i): v for i, v in enumerate(values[1:])})
                if arm == "roles":
                    order = list(range(3))
                    rng.shuffle(order)
                    assert all(available[p, i] == tuple(reference[p, i][c] for c in order)
                               for i in range(71))
            excluded = blanket(menu)
            charts = registration(menu, available)
            report = receipt["records"][case]["scores"][arm]
            assert report == sealed[case][arm]
            retained, events = audit_score(report, charts, excluded, available)
            assert len(retained["train"]) == len(retained["hold"]) == 8
            if arm == "continuation":
                reference = available
                assert [*charts["train"], *charts["hold"]] == [
                    (*row["panels"], row["start"], row["start"]) for row in truth[case]["pairs"]
                ]
                claimed_rule = tuple(truth[case]["rule"])
                seen = {}
                for row in truth[case]["pairs"]:
                    a, b = row["panels"]
                    s = row["start"]
                    edit = row["edited_body_index"]
                    for offset, label in enumerate(row["clean_target"]):
                        site = s + offset
                        actual = number(available[b, site])
                        assert (label != actual) == (site == edit)
                        if site == edit:
                            seen[b, site] = claimed_rule
                    names = {}
                    signature = [names.setdefault(available[a, s + i], len(names)) for i in SIDES]
                    assert signature == row["signature"]
                observed = {b: rule for batch in events.values() for _, b, _, _, rule in batch
                            if rule is not None}
                assert len(seen) == 3 and observed == seen
                ncoords += len(observed)
                correct = report["call"] and report["observed"]["rule"] == list(claimed_rule)
                assert correct == receipt["records"][case]["correct_call"]
                positive += correct
            else:
                changes = [(b, c) for batch in events.values() for _, b, _, _, c in batch if c is not None]
                assert {b for b, _ in changes} == set(seen)
                ncoords += len(changes)
                false_calls += report["call"]
    assert (positive, false_calls) == (receipt["positives"], receipt["false_calls"])
    assert receipt["passed"] == (positive >= 18 and false_calls <= 2)
    result = {"verified": True, "started_utc": started, "finished_utc": stamp(),
              "wall_seconds": perf_counter() - tick, "triangles_rebuilt": triangles,
              "pupil_edit_coordinates": ncoords, "null_draws_replayed": len(packets) * 2 * 399,
              "plant_receipt_digest": digest(receipt)}
    (RESULTS / "plants_replay.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plants", "eye"))
    args = parser.parse_args()
    (plants if args.stage == "plants" else eye)()
