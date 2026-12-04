"""Replay W212 from physical rows, masks and anonymous alignment equality."""

import argparse
from collections import Counter
import csv
from itertools import combinations, product
from math import comb
import re
import time

from linked import LABELS, LENGTHS, MODES, ORDER, PAIRS, TRAIN, TRANSFER, panel_slice
from run import ARMS, DATA, GEN, RESULTS, dump, load, no_double, null_body, sha, utc
from replay import mask_parser as w148_mask


BITS_RUN = re.compile("1+")


def physical_bodies():
    """Derive triangle digits, physical coverage and zero-based body offsets."""
    records = load(DATA / "messages.json")["messages"]
    csv_rows = {}
    with (DATA / "trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            key = row["message"], int(row["index"])
            assert key not in csv_rows
            csv_rows[key] = row
    result = {}
    tally = Counter()
    for body, length in zip(ORDER, LENGTHS):
        long_name = ("east" if body.startswith("E") else "west") + body[1:]
        record = records[long_name]
        rows = record["rows"]
        consumed = []
        sid = 0
        physical = []
        for upper in range(0, len(rows), 2):
            lower = upper + 1
            for col in range(0, max(len(rows[upper]), len(rows[lower])), 3):
                shapes = (
                    ("up", ((upper, col), (upper, col + 1), (lower, col))),
                    ("down", ((lower, col + 2), (lower, col + 1), (upper, col + 2))),
                )
                for direction, locations in shapes:
                    flags = [c < len(rows[r]) for r, c in locations]
                    if not any(flags):
                        continue
                    assert all(flags)
                    digits = "".join(str(rows[r][c]) for r, c in locations)
                    value = int(digits, 5)
                    row = csv_rows.pop((long_name, sid))
                    assert row["digits_base5"] == digits and int(row["value"]) == value
                    assert row["type"] == direction and int(row["row_pair"]) == upper // 2
                    entry = record["trigrams"][sid]
                    assert entry["coordinates"] == [list(pair) for pair in locations]
                    assert entry["index"] == sid and entry["value"] == value
                    assert record["values"][sid] == value
                    physical.append(value)
                    consumed.extend(locations)
                    sid += 1
        all_eyes = [(r, c) for r, row in enumerate(rows) for c in range(len(row))]
        assert sorted(consumed) == all_eyes and sid == length + 1
        result[body] = physical[1:]
        tally["raw_triangles"] += sid
        tally["physical_eyes"] += len(consumed)
    assert not csv_rows
    return result, dict(tally)


def core_relation(panel, name):
    a, b = PAIRS[name]
    left = panel[a.body][slice(*a.core)]
    right = panel[b.body][slice(*b.core)]
    assert len(left) == len(right)
    assert all((left[i] == left[j]) == (right[i] == right[j])
               for i, j in combinations(range(len(left)), 2))
    return frozenset(zip(left, right))


def geometric_rows(panel, name, relation):
    rows = []
    starts = [range(leg.halo[0], leg.halo[1] - 1) for leg in PAIRS[name]]
    for locations in product(*starts):
        kept_glyphs, markers, excluded = [], set(), set()
        for leg, start in zip(PAIRS[name], locations):
            glyphs = panel[leg.body]
            kept = [glyphs[i] for i in range(*leg.halo) if i not in (start, start + 1)]
            kept_glyphs.append(kept)
            markers.add(glyphs[start])
            excluded.update([glyphs[start + 1], *kept])
        arrows = frozenset(zip(*kept_glyphs))
        if len(arrows) == 2 and arrows <= relation:
            rows.append((markers, excluded))
    return rows


def independent_mask(glyphs, pool, mode):
    bitmap = "".join("1" if glyph in pool else "0" for glyph in glyphs)
    runs = list(BITS_RUN.finditer(bitmap))
    counts = [match.end() - match.start() for match in runs]
    blocks = []
    if counts and max(counts) > 4:
        return None
    skips = counts
    if counts and mode == "constant":
        least, larger = divmod(sum(counts), len(counts))
        skips = sorted([least + 1] * larger + [least] * (len(counts) - larger))
    for match, count in zip(runs, skips):
        lo, stop = match.span()
        end = stop + count
        if end > len(glyphs) or set(bitmap[stop:end]) != {"0"}:
            return None
        blocks.append((lo, end))
    removed = {i for lo, hi in blocks for i in range(lo, hi)}
    assert removed == w148_mask(glyphs, pool, mode, None)
    return blocks


def grade(panel, names, name, relation, pool, mode):
    if pool is None:
        return {"reason": "no_nominee"}
    blocks = {}
    for leg in PAIRS[name]:
        if leg.body not in blocks:
            blocks[leg.body] = independent_mask(panel[leg.body], pool, mode)
    for leg in PAIRS[name]:
        gone = blocks[leg.body]
        if gone is None:
            return {"reason": "body_parse"}
        ledger = {i for lo, hi in gone for i in range(lo, hi)}
        for other_name in names:
            for other in PAIRS[other_name]:
                if other.body == leg.body and ledger.intersection(range(*other.core)):
                    return {"reason": "core_deletion"}
    reduced = []
    for leg in PAIRS[name]:
        zone = set(range(*leg.halo))
        parts = [list(block) for block in blocks[leg.body] if zone.intersection(range(*block))]
        if any(set(range(*block)) - zone for block in parts):
            return {"reason": "halo_crossing"}
        gone = {i for block in parts for i in range(*block)}
        kept = sorted(zone - gone)
        reduced.append({"kept": kept, "glyphs": [panel[leg.body][i] for i in kept], "blocks": parts})
    a, b = reduced
    if len(a["kept"]) != len(b["kept"]) or len(a["kept"]) < 2 or not (a["blocks"] or b["blocks"]):
        return {"reason": "halo_width_or_no_block"}
    arrows = set(zip(a["glyphs"], b["glyphs"]))
    if len(arrows) < 2 or not arrows <= relation:
        return {"reason": "core_map"}
    return {"reason": "pass", "legs": reduced, "arrows": [list(arrow) for arrow in sorted(arrows)]}


def shortlist_from_literal_triples(opportunities, excluded, counts):
    if not opportunities:
        return []
    # Literal menu, traversed once for all position opportunities. A marker must
    # occur at the first cell of each two-cell deletion and nowhere in the core.
    found = []
    masks = [(sum(1 << x for x in needed), sum(1 << x for x in banned | excluded))
             for needed, banned in opportunities]
    for a, b, c in combinations(LABELS, 3):
        chosen = (1 << a) | (1 << b) | (1 << c)
        if any(chosen & need == need and chosen & ban == 0 for need, ban in masks):
            found.append([a, b, c])
    counts["literal_triple_checks"] += comb(len(LABELS), 3)
    return found


def check_training(panel, selection, counts):
    relations = {name: core_relation(panel, name) for name in TRAIN}
    excluded = {glyph for relation in relations.values() for arrow in relation for glyph in arrow}
    pools_by_pair = {}
    for name in TRAIN:
        counts["training_placement_checks"] += 9
        opportunities = geometric_rows(panel, name, relations[name])
        assert selection["map_opportunities"][name] == len(opportunities)
        pools_by_pair[name] = shortlist_from_literal_triples(opportunities, excluded, counts)
        assert selection["pair_shortlist"][name] == len(pools_by_pair[name])
    assert selection["joint_shortlist"] == len(
        set(map(tuple, pools_by_pair[TRAIN[0]])) & set(map(tuple, pools_by_pair[TRAIN[1]]))
    )
    for mode in MODES:
        accepted = {}
        for name in TRAIN:
            accepted[name] = {}
            for pool in pools_by_pair[name]:
                row = grade(panel, TRAIN, name, relations[name], pool, mode)
                counts["training_body_replay_trials"] += 1
                if row["reason"] == "pass":
                    accepted[name][tuple(pool)] = row
        result = selection["modes"][mode]
        joint = sorted(set(accepted[TRAIN[0]]) & set(accepted[TRAIN[1]]))
        for name in TRAIN:
            assert list(map(list, sorted(accepted[name]))) == result["pair_pass_candidates"][name]
        assert len(joint) == result["joint_passes"] and [list(pool) for pool in joint] == result["tops"]
        nominee = list(joint[0]) if len(joint) == 1 else None
        assert nominee == result["nominee"]
        if nominee:
            assert {name: accepted[name][tuple(nominee)] for name in TRAIN} == result["nominee_aligned"]


def check_transfer(panel, selection, prediction, counts):
    nominees = {mode: selection["modes"][mode]["nominee"] for mode in MODES}
    modes = {mode: (nominees[mode], mode) for mode in MODES}
    modes["constant_linked_pool"] = nominees["linked"], "constant"
    for name in TRANSFER:
        relation = core_relation(panel, name)
        opportunities = geometric_rows(panel, name, relation)
        assert prediction["map_opportunities"][name] == len(opportunities)
        counts["transfer_placement_checks"] += 9
        for mode, (pool, parse_mode) in modes.items():
            trial = grade(panel, TRANSFER, name, relation, pool, parse_mode)
            assert trial == prediction["trials"][mode][name]
            counts["transfer_parser_calls"] += pool is not None
            counts["credited_transfer_alignments"] += trial["reason"] == "pass"


def check_qualification(counts):
    panels = load(GEN / "qualification_panels.json")
    truth = load(GEN / "qualification_truth.json")
    training = load(GEN / "qualification_training.json")
    prediction = load(GEN / "qualification_transfer.json")
    receipt = load(RESULTS / "qualification.json")
    for stage, digest in receipt["seals"].items():
        assert sha(GEN / f"qualification_{stage}.json") == digest
    exact, false = 0, 0
    for arms, expected, trained, predicted in zip(panels, truth, training, prediction):
        assert all(Counter(arms["linked"][body]) == Counter(arms["detached"][body]) for body in ORDER)
        expected_swaps = {}
        for name, legs in PAIRS.items():
            for leg, kept in zip(legs, expected["retained"][name]):
                gone = sorted(set(range(*leg.halo)) - set(kept))
                assert len(gone) == 2 and gone[1] == gone[0] + 1
                marker, filler = gone
                assert arms["linked"][leg.body][marker] in expected["pool"]
                expected_swaps[leg.body, leg.halo] = (filler, next(i for i in kept if i > filler))
        for body in ORDER:
            derived = arms["linked"][body].copy()
            for (which, _), (i, j) in expected_swaps.items():
                if body == which:
                    assert derived[i] != derived[j]
                    derived[i], derived[j] = derived[j], derived[i]
            assert derived == arms["detached"][body]
            assert all(no_double(arms[arm][body]) for arm in ARMS)
        counts["matched_halo_swaps"] += len(expected_swaps)
        for arm in ARMS:
            check_training(panel_slice(arms[arm], TRAIN), trained[arm], counts)
            check_transfer(panel_slice(arms[arm], TRANSFER), trained[arm], predicted[arm], counts)
        transfers = predicted["linked"]["trials"]["linked"]
        exact += trained["linked"]["modes"]["linked"]["nominee"] == expected["pool"] and all(
            row["reason"] == "pass" and [leg["kept"] for leg in row["legs"]] == expected["retained"][name]
            for name, row in transfers.items()
        )
        false += all(row["reason"] == "pass" for row in predicted["detached"]["trials"]["linked"].values())
    assert exact == receipt["exact"] and false == receipt["detached"]


def check_eye(counts):
    eye, physical = physical_bodies()
    counts.update(physical)
    fixed = {body: set() for body in ORDER}
    for name in PAIRS:
        for leg in PAIRS[name]:
            fixed[leg.body].update(range(*leg.core))
    panels = load(GEN / "eye_and_null_panels.json")
    assert panels[0] == eye and len(panels) == 400
    training = load(GEN / "eye_and_null_training.json")
    prediction = load(GEN / "eye_and_null_transfer.json")
    attempts = load(GEN / "eye_null_attempts.json")
    receipt = load(RESULTS / "eye.json")
    for stage, digest in receipt["seals"].items():
        assert sha(GEN / f"eye_and_null_{stage}.json") == digest
    for draw, (panel, trained, predicted) in enumerate(zip(panels, training, prediction)):
        if draw:
            for body in ORDER:
                body_sample = panel[body]
                assert Counter(body_sample) == Counter(eye[body]) and no_double(body_sample)
                assert all(body_sample[i] == eye[body][i] for i in fixed[body])
                assert null_body(body, eye[body], fixed[body], draw) == (body_sample, attempts[draw - 1][body])
                counts["null_body_replays"] += 1
        check_training(panel_slice(panel, TRAIN), trained, counts)
        check_transfer(panel_slice(panel, TRANSFER), trained, predicted, counts)
    reference = prediction[0]["passes"]["linked"]
    assert receipt["extreme"] == sum(row["passes"]["linked"] >= reference for row in prediction[1:])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualification", "eye"))
    args = parser.parse_args()
    start = time.perf_counter()
    cpu = time.process_time()
    counts = Counter()
    {"qualification": check_qualification, "eye": check_eye}[args.stage](counts)
    receipt = {
        "utc": utc(),
        "checks": dict(sorted(counts.items())),
        "seconds": time.perf_counter() - start,
        "cpu_seconds": time.process_time() - cpu,
    }
    dump(RESULTS / f"replay_{args.stage}.json", receipt)
    print(receipt, flush=True)
