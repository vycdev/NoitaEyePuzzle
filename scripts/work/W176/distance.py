"""W176 follow-up B: exact lower bounds on disputed crib positions."""

import itertools
import json
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass

from scripts.work.W176 import replay, screen


@dataclass(frozen=True)
class Demands:
    counts: dict
    largest: dict
    loss: int


def demands(pairs):
    counts = defaultdict(Counter)
    for letters, glyphs in pairs:
        assert len(letters) == len(glyphs)
        for letter, glyph in zip(letters, glyphs):
            counts[glyph][letter] += 1
    largest = {g: max(row.values()) for g, row in counts.items()}
    return Demands(dict(counts), largest, sum(sum(row.values()) - largest[g] for g, row in counts.items()))


def combine(left, right):
    counts = left.counts.copy()
    for glyph, group in right.counts.items():
        counts[glyph] = counts[glyph] + group if glyph in counts else group
    largest = {g: max(row.values()) for g, row in counts.items()}
    return Demands(counts, largest, sum(sum(row.values()) - largest[g] for g, row in counts.items()))


def merge_loss(left, right):
    loss = left.loss + right.loss
    for glyph, a in left.counts.items():
        b = right.counts.get(glyph)
        if b is None:
            continue
        upper = left.largest[glyph] + right.largest[glyph]
        if len(a) == len(b) == 1:
            if a.keys() != b.keys():
                loss += min(left.largest[glyph], right.largest[glyph])
        else:
            best = max(left.largest[glyph], right.largest[glyph])
            for letter, count in a.items():
                best = max(best, count + b.get(letter, 0))
            loss += upper - best
    return loss


def signatures(bodies, cribs):
    head, named, unnamed = screen.clips(cribs)
    heads = {(i, start): demands([(head, bodies[i][start:start + len(head)])])
             for i, start in itertools.product(range(6), screen.OFFSETS)}
    tail_arms = []
    for lines in (named, (unnamed,)):
        bank = {}
        for body, distance, index in itertools.product(range(6, 9), screen.DISTANCES, range(len(lines))):
            line = lines[index]
            start = screen.end_start(bodies[body], line, distance)
            bank[body, distance, index] = demands([(line, bodies[body][start:start + len(line)])])
        tail_arms.append(bank)
    return heads, *tail_arms


def min_and_ties(values):
    smallest = min(values)
    return {"minimum": smallest, "ties": sum(value == smallest for value in values),
            "histogram": dict(sorted(Counter(values).items()))}


def measure(bodies, cribs, deadline, keep_all=False):
    heads, named, unnamed = signatures(bodies, cribs)
    pairs = {
        (a, b, name, distance): combine(named[a, distance, name], unnamed[b, distance, 0])
        for (a, b), name, distance in itertools.product(screen.PAIRS, range(8), screen.DISTANCES)
    }
    params, joint_costs = [], []
    for coordinates, head in heads.items():
        if time.perf_counter() >= deadline:
            raise TimeoutError("600-second distance budget exhausted")
        for tail_coordinates, tails in pairs.items():
            joint_costs.append(merge_loss(head, tails))
            if keep_all:
                params.append((*coordinates, *tail_coordinates))
    summary = {
        role: min_and_ties([value.loss for value in rows.values()])
        for role, rows in zip(("head", "named", "unnamed"), (heads, named, unnamed))
    }
    summary["joint"] = min_and_ties(joint_costs)
    if keep_all:
        return summary, dict(zip(params, joint_costs))
    return {role: row["minimum"] for role, row in summary.items()}


def loss_by_occurrences(pairs):
    occurrences = sorted((glyph, letter) for plain, cipher in pairs for letter, glyph in zip(plain, cipher))
    result = 0
    for _, group in itertools.groupby(occurrences, key=lambda pair: pair[0]):
        partition = [sum(1 for _ in bucket) for _, bucket in itertools.groupby(group)]
        result += sum(partition) - max(partition)
    return result


def replay_eye(report, by_layout, physical, lines):
    independent_joint = []
    independent_local = {"head": {}, "named": {}, "unnamed": {}}
    for panel, start, (a, b), index, distance in itertools.product(
        range(6), (0, 2, 5, 9, 20, 24), itertools.permutations((6, 7, 8), 2), range(8), range(5)
    ):
        layout = (panel, start, a, b, index, distance)
        pairs = replay.physical_clip_pairs(physical, lines, layout)
        distance_report = loss_by_occurrences(pairs)
        assert distance_report == by_layout[layout]
        independent_joint.append(distance_report)
        for role, key, pair in zip(
            ("head", "named", "unnamed"), ((panel, start), (a, index, distance), (b, distance)), pairs
        ):
            if key not in independent_local[role]:
                independent_local[role][key] = loss_by_occurrences([pair])
    assert len(independent_joint) == len(by_layout) == 8640
    assert report["joint"] == min_and_ties(independent_joint)
    for role, values in independent_local.items():
        assert report[role] == min_and_ties(list(values.values()))


def brute_checks():
    cells = tuple(itertools.product(range(3), "XY"))
    checks = 0
    for diagram in itertools.product(cells, repeat=4):
        labels, text = zip(*diagram)
        exact = min(sum(chart[glyph] != letter for glyph, letter in diagram)
                    for chart in itertools.product("XY", repeat=3))
        pairs = [(text[:1], labels[:1]), (text[1:3], labels[1:3]), (text[3:], labels[3:])]
        assert loss_by_occurrences(pairs) == demands(pairs).loss == exact
        assert merge_loss(demands(pairs[:1]), combine(demands(pairs[1:2]), demands(pairs[2:]))) == exact
        checks += 1
    return checks


def damaged_plant(case, lines):
    pairs = replay.physical_clip_pairs(case["bodies"], lines, case["layout"])
    classes = defaultdict(list)
    for role, (_, glyphs) in enumerate(pairs):
        for offset, glyph in enumerate(glyphs):
            classes[glyph].append((role, offset))
    mutations = [positions[1] for _, positions in sorted(classes.items()) if len(positions) >= 2][:2]
    assert len(mutations) == 2
    edited = [(list(text), glyphs) for text, glyphs in pairs]
    losses = []
    for degree in range(3):
        if degree:
            role, offset = mutations[degree - 1]
            text = edited[role][0]
            text[offset] = "A" if text[offset] != "A" else "E"
        assert demands(edited).loss == loss_by_occurrences(edited) == degree
        losses.append(degree)
    return losses


def null_rows(packet, bodies, cribs, deadline):
    scores = {"line_shuffles": [], "suffix_shuffles": []}
    for i in range(199):
        changed = packet["line_shuffles"][i]
        shuffled = screen.Cribs(*(tuple(changed[role]) for role in ("head", "named", "unnamed")))
        for name, corpus, text in (
            ("line_shuffles", bodies, shuffled), ("suffix_shuffles", packet["suffix_shuffles"][i], cribs)
        ):
            scores[name].append(measure(corpus, text, deadline))
    return scores


def main():
    start = screen.utc()
    began = time.perf_counter()
    deadline = began + 600
    _, cribs = screen.read_source()
    lines = replay.source_lines()
    bulk = json.loads((screen.GENERATED / "PRIMARY_INPUTS.json").read_text())
    small_checks = brute_checks()
    sensitivity = [damaged_plant(case, lines) for case in bulk["plants"]]
    bodies = tuple(body[1:] for body in screen.read_csv())
    physical = tuple(body[1:] for body in replay.physical_bodies())
    observed, all_costs = measure(bodies, cribs, deadline, keep_all=True)
    replay_eye(observed, all_costs, physical, lines)
    try:
        nulls = null_rows(bulk, bodies, cribs, deadline)
    except TimeoutError:
        nulls = {}
    lower_inclusive = {
        name: 1 + sum(row["joint"] <= observed["joint"]["minimum"] for row in bank)
        for name, bank in nulls.items()
    }
    receipt = {
        "start": start, "end": screen.utc(), "wall_seconds": time.perf_counter() - began,
        "tiny_exhaustive_checks": small_checks, "plant_distances_zero_one_two_edits": sensitivity,
        "replayed_joint_placements": len(all_costs), "eye": observed,
        "nulls": nulls, "joint_p_numerators_over_200": lower_inclusive,
        "cap_reached": not nulls,
    }
    screen.firm_write(screen.RESULTS / "DISTANCE.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("eye", "joint_p_numerators_over_200", "wall_seconds")}))


def independent_rank_replay():
    start = screen.utc()
    began = time.perf_counter()
    reference = json.loads((screen.RESULTS / "DISTANCE.json").read_text())
    bulk = json.loads((screen.GENERATED / "PRIMARY_INPUTS.json").read_text())
    original = replay.source_lines()
    physical = tuple(body[1:] for body in replay.physical_bodies())
    threshold = reference["eye"]["joint"]["minimum"]
    settings = [(i, s, a, b, name, d) for i, s, (a, b), name, d in itertools.product(
        range(6), (0, 2, 5, 9, 20, 24), itertools.permutations((6, 7, 8), 2), range(8), range(5)
    )]
    audit = {}
    capped = False
    for arm, bank in reference["nulls"].items():
        replayed = 0
        positive = 0
        layout_checks = 0
        for i, baseline in enumerate(bank):
            if time.perf_counter() - began >= 600:
                capped = True
                break
            packet, lines = physical, original
            if arm == "line_shuffles":
                lines = tuple(bulk[arm][i][part] for part in ("head", "named", "unnamed"))
            else:
                packet = bulk[arm][i]
            passes = False
            for loc in settings:
                layout_checks += 1
                comparisons = replay.physical_clip_pairs(packet, lines, loc)
                if loss_by_occurrences(comparisons) <= threshold:
                    passes = True
                    break
            assert passes == (baseline["joint"] <= threshold), (arm, i)
            replayed += 1
            positive += passes
        audit[arm] = {"replayed": replayed, "at_or_below_eye_loss": positive, "layout_checks": layout_checks}
        if not capped:
            assert 1 + positive == reference["joint_p_numerators_over_200"][arm]
    receipt = {"start": start, "end": screen.utc(), "wall_seconds": time.perf_counter() - began,
               "threshold": threshold, "cap_reached": capped, "audit": audit}
    screen.firm_write(screen.RESULTS / "DISTANCE_RANK_REPLAY.json", receipt)
    print(json.dumps(receipt), flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--replay-null-ranks"]:
        independent_rank_replay()
    elif not sys.argv[1:]:
        main()
    else:
        raise SystemExit("usage: distance.py [--replay-null-ranks]")
