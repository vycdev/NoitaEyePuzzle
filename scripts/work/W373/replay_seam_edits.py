"""Independent physical replay of the missing-letter and separator menus."""

from collections import Counter, defaultdict
import hashlib
from itertools import groupby, permutations
import json
import random
from time import perf_counter

from framing import ROOT
from replay import physical, read_source


OUT = ROOT / "results/work/W373/seam_edits_replay.json"


def enumerate_cases(units, bodies, seams):
    groups = {}
    for pair, lines in units.items():
        n, m = map(len, lines)
        variants = [[("none", -1, -1)]]
        for action in ("omit", "insert"):
            variants.append([(action, side, i) for side, width in enumerate((n, m))
                             for i in range(action == "insert", width)])
        for batch in variants:
            for edit in batch:
                group = []
                for panel, body in bodies.items():
                    for cut in (24, *seams[panel]):
                        layout = aligned(body, cut, (n, m), edit)
                        if layout is None:
                            continue
                        group.append((panel, cut, layout))
                groups[(pair, edit)] = group
    return groups


def aligned(body, cut, lengths, edit):
    kind, side, occurrence = edit
    widths = list(lengths)
    if kind == "omit":
        widths[side] -= 1
    elif kind == "insert":
        widths[side] += 1
    if cut < widths[0] or cut + widths[1] > len(body):
        return None
    emitted = [body[cut - widths[0]:cut], body[cut:cut + widths[1]]]
    selected = [list(range(lengths[0])), list(range(lengths[0], sum(lengths)))]
    separator = None
    if kind == "insert":
        raw_line = list(emitted[side])
        separator = raw_line.pop(occurrence)
        emitted[side] = raw_line
    elif kind == "omit":
        selected[side].pop(occurrence)
    tape = list(emitted[0]) + list(emitted[1])
    positions = selected[0] + selected[1]
    by_label = defaultdict(list)
    for label, i in zip(tape, positions):
        by_label[label].append(i)
    first_glyphs = set(emitted[0])
    forecasts = sum(label in first_glyphs for label in emitted[1])
    collisions = [tuple(slots) for slots in by_label.values() if len(slots) > 1]
    return tape, positions, separator, by_label, collisions, forecasts, list(emitted[1]), tuple(widths)


def compatible(plain, layout):
    _, _, separator, by_label, collisions, *_ = layout
    if separator in by_label:
        return False
    return all(all(plain[slot] == plain[slots[0]] for slot in slots[1:]) for slots in collisions)


def join(plain, origin, target):
    _, _, marker_a, a, _, f_a, _, _ = origin
    _, _, marker_b, b, _, f_b, tail, _ = target
    if min(f_a, f_b) < 5 or marker_a != marker_b or sum(glyph in a for glyph in tail) < 5:
        return False
    return all(plain[a[glyph][0]] == plain[b[glyph][0]] for glyph in a.keys() & b.keys())


def totals(cases, units, compare=None):
    tallies = {kind: Counter(eligible=0, registered=0, compatible=0, registered_compatible=0,
                             qualified=0, registered_qualified=0, transfers=0, registered_transfers=0)
               for kind in ("none", "omit", "insert")}
    survivors = []
    for (pair, edit), placements in cases.items():
        plain = units[pair][0] + units[pair][1]
        summary = tallies[edit[0]]
        valid = []
        for panel, cut, window in placements:
            is_registered = cut == 24 or 9 <= cut <= 48
            summary["eligible"] += 1
            summary["registered"] += is_registered
            if not compatible(plain, window):
                continue
            good = window[5] >= 5
            summary["compatible"] += 1
            summary["registered_compatible"] += is_registered
            summary["qualified"] += good
            summary["registered_qualified"] += good and is_registered
            if compare is not None:
                survivors.append((pair, edit, panel, cut, good))
            if good:
                valid.append((panel, is_registered, window))
        for (p, reg_p, a), (q, reg_q, b) in permutations(valid, 2):
            if p != q and join(plain, a, b):
                summary["transfers"] += 1
                summary["registered_transfers"] += reg_p and reg_q
    if compare is not None:
        assert all(tallies[kind] == compare[kind] for kind in tallies)
        assert survivors == [(row["pair"], tuple(row["edit"]), row["window"]["panel"], row["window"]["cut"], row["qualified"])
                             for row in compare["accepted_windows"]]
    return [[tallies[kind][metric] for metric in ("compatible", "qualified", "transfers")] for kind in tallies]


def minimum(tape, plain):
    lower_bound = 0
    for _, group in groupby(sorted(zip(tape, plain)), key=lambda entry: entry[0]):
        units = [letter for _, letter in group]
        lower_bound += min(sum(other != named for other in units) for named in set(units))
    return lower_bound


def check_distance(distance, bodies, units):
    first, last = units[distance["pair"]]
    cut = distance["cut"]
    tape = bodies[distance["panel"]]
    left, right = tape[cut - len(first):cut], tape[cut:cut + len(last)]
    actual = [minimum(left, first), minimum(right, last), minimum(left + right, first + last)]
    assert actual == [distance[k] for k in ("first", "second", "joint")]


def check_planted(recorded, packet, units):
    first, second = units[recorded["pair"]]
    plain = first + second
    lengths = (len(first), len(second))
    names = packet["chart"]
    assert all(len(aliases) == 2 for aliases in names.values())
    assert len({g for aliases in names.values() for g in aliases}) == 2 * len(names)
    for arm, bodies in packet["arms"].items():
        assert all(all(a != b for a, b in zip(tape, tape[1:])) for tape in bodies.values())
        applied = recorded["edit"] if arm == "planted" else recorded["alternate"]
        testing = recorded["edit"]
        decoded = []
        for panel, cut in recorded["panels_cuts"]:
            exact = aligned(bodies[panel], cut, lengths, applied)
            tape, indices, separator, *_ = exact
            assert all(glyph in names[plain[i]] for glyph, i in zip(tape, indices))
            assert separator == recorded["separator"]
            decoded.append(aligned(bodies[panel], cut, lengths, testing))
        valid = [compatible(plain, view) for view in decoded]
        assert recorded["arms"][arm]["local_compatible"] == valid
        assert recorded["arms"][arm]["local_forecasts"] == [view[5] for view in decoded]
        assert recorded["arms"][arm]["directed"] == [all(valid) and join(plain, a, b) for a, b in (decoded, decoded[::-1])]


def run():
    start = perf_counter()
    saved = json.loads((ROOT / "results/work/W373/seam_edits.json").read_text(encoding="utf-8"))
    bulk = (ROOT / "generated/work_W373/seam_edit_plants.json").read_bytes()
    packets = json.loads(bulk)
    units = read_source()["letter"]
    bodies, seams = physical()
    cases = enumerate_cases(units, bodies, seams)
    totals(cases, units, saved["observed"])
    for row in saved["replacement_distances"]:
        check_distance(row, bodies, units)
    assert len(saved["plants"]) == len(packets)
    for recorded, packet in zip(saved["plants"], packets):
        check_planted(recorded, packet, units)
    rng = random.Random(saved["null"]["seed"])
    for expected in saved["null"]["draw_counts"]:
        changed = {}
        for pair in "AB":
            changed[pair] = []
            for line in units[pair]:
                values = list(line)
                rng.shuffle(values)
                changed[pair].append(tuple(values))
        assert totals(cases, changed) == expected
    receipt = {"eye_windows": sum(map(len, cases.values())), "distance_windows": len(saved["replacement_distances"]),
               "plants": len(packets), "plant_arms": 2 * len(packets), "plant_bulk_sha256": hashlib.sha256(bulk).hexdigest(),
               "plant_bulk_bytes": len(bulk), "null_draws": len(saved["null"]["draw_counts"]),
               "runtime_seconds": perf_counter() - start}
    OUT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt))


if __name__ == "__main__":
    run()
