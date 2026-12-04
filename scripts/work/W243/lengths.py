"""One-pupil contour sensitivity at two shorter widths and all longer widths."""

import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

import qualify
import replay
import run
import screen

MODES = (10, 11, "13+")
SEED = 202612042436
DIRECT_NULLS = 24


def closed_anchors(tapes, starts, width, arm):
    """Match closed targets by inverting them at each raw window's entry."""
    entries = defaultdict(lambda: defaultdict(list))
    closed_targets = defaultdict(list)
    for panel, (tape, positions) in enumerate(zip(tapes, starts)):
        trace, states = replay.lookup_timeline(tape, arm)
        for start in positions:
            steps = trace[start:start + width]
            entries[states[start]][tape[start:start + width]].append((panel, start))
            if steps.count("1") == steps.count("3") and steps.count("2") == steps.count("4"):
                closed_targets[steps].append((panel, start))

    hits = []
    for steps, targets in closed_targets.items():
        for entry, by_raw in entries.items():
            implied = replay.inverse(steps, entry, arm)
            for index, replacement in enumerate(implied):
                for observed in replay.ALPHABET.replace(replacement, ""):
                    raw = qualify.replace(implied, index, observed)
                    for panel, start in by_raw.get(raw, ()):
                        for target, target_start in targets:
                            if panel != target:
                                hits.append(screen.Repair(panel, start, target, target_start, index,
                                                         int(replacement), steps))
    return sorted(hits)


def forward_inclusive(tapes, starts, width, arm):
    """Check all targets including closed ones by forward raw substitution."""
    table = screen.TABLES[arm]
    by_code = defaultdict(list)
    originals = []
    for panel, (tape, positions) in enumerate(zip(tapes, starts)):
        raw = tuple(map(int, tape))
        steps, states = screen.timeline(raw, table)
        for start in positions:
            original = screen.pack(steps[start:start + width])
            originals.append((panel, start, raw, states, original))
            by_code[original].append((panel, start))

    hits = []
    for panel, start, raw, states, original in originals:
        for index, replacement, code in screen.variants(raw, states, original, start, width, table):
            for target, target_start in by_code.get(code, ()):
                if panel != target and code != original:
                    hits.append(screen.Repair(panel, start, target, target_start,
                                              index, replacement, screen.unpack(code, width)))
    return sorted(hits)


def pupil_bounds(runs):
    return [{pupil: (3 * first, 3 * last)
             for first, last in panel for pupil in range(3 * first, 3 * last)} for panel in runs]


def span_at(bounds, width):
    return [tuple(i for i, (_, end) in sorted(panel.items()) if i + width <= end)
            for panel in bounds]


def maximal_interval(tapes, bounds, original_traces, arm, anchor):
    src, dst = anchor.edited_panel, anchor.target_panel
    edit = anchor.edited_start + anchor.position
    offset = anchor.target_start - anchor.edited_start
    edited_raw = qualify.replace(tapes[src], edit, str(anchor.replacement))
    steps = replay.literal_rewrite(edited_raw, arm)
    target = original_traces[dst]
    original = original_traces[src]
    assert steps[edit] != original[edit] and steps[edit] == target[edit + offset]
    assert steps[:edit] == original[:edit]

    src_lo, src_hi = bounds[src][edit]
    dst_lo, dst_hi = bounds[dst][edit + offset]
    lo = max(src_lo, dst_lo - offset)
    hi = min(src_hi, dst_hi - offset)
    mismatches = [i for i in range(lo, hi) if steps[i] != target[i + offset]]
    assert edit not in mismatches
    first = max((i + 1 for i in mismatches if i < edit), default=lo)
    last = next((i for i in mismatches if i > edit), hi)
    assert first <= anchor.edited_start
    assert last >= anchor.edited_start + len(anchor.steps)

    # Rebuild the maximal equal run by walking out from the changed pupil.
    forward, _ = screen.timeline(tuple(map(int, edited_raw)), screen.TABLES[arm])
    direct = "".join(map(str, forward))
    assert direct == steps
    direct_first = edit
    while direct_first > lo and direct[direct_first - 1] == target[direct_first - 1 + offset]:
        direct_first -= 1
    direct_last = edit + 1
    while direct_last < hi and direct[direct_last] == target[direct_last + offset]:
        direct_last += 1
    assert (first, last) == (direct_first, direct_last)

    coordinates = replay.coordinates(steps[first:last])
    target_coordinates = replay.coordinates(target[first + offset:last + offset])
    assert coordinates == target_coordinates
    return first, last, edit, offset, steps, coordinates


def longer(tapes, bounds, traces, arm, anchors):
    representatives = []
    details = []
    direct_13 = []
    seen = set()
    for hit in anchors:
        edit = hit.edited_start + hit.position
        offset = hit.target_start - hit.edited_start
        physical_key = (hit.edited_panel, hit.target_panel, edit, offset, hit.replacement)
        if physical_key in seen:
            continue
        seen.add(physical_key)
        start, stop, _, _, steps, coordinates = maximal_interval(tapes, bounds, traces, arm, hit)
        widths = set()
        count = 0
        best = None
        for first in range(start, edit + 1):
            for last in range(max(first + 13, edit + 1), stop + 1):
                width = last - first
                if width == 13:
                    direct_13.append(screen.Repair(hit.edited_panel, first, hit.target_panel,
                                                  first + offset, edit - first, hit.replacement,
                                                  steps[first:last]))
                if coordinates[last - start] == coordinates[first - start]:
                    continue
                count += 1
                widths.add(width)
                if best is None or width > len(best.steps):
                    best = screen.Repair(hit.edited_panel, first, hit.target_panel, first + offset,
                                         edit - first, hit.replacement, steps[first:last])
        if best is not None:
            representatives.append(best)
            proof = replay.verify_repair(tapes, len(best.steps), arm, best)
            details.append({"maximal_interval_edited": [start, stop],
                            "maximal_interval_target": [start + offset, stop + offset],
                            "nonclosed_intervals": count, "admissible_widths": sorted(widths),
                            "witness": best, "proof": proof})
    return sorted(representatives), details, sorted(direct_13)


def finite_controls():
    rng = random.Random(SEED)
    controls = 0
    for arm in run.ARMS:
        for width in (13, 16, 19, 22):
            for _ in range(4):
                while True:
                    left = qualify.draw_digits(rng, 3 + width)
                    prefix = qualify.draw_digits(rng, 6)
                    left_trace = replay.literal_rewrite(left, arm)
                    motif = left_trace[3:]
                    if replay.coordinates(motif)[-1] != 0j:
                        break
                _, right_entries = replay.lookup_timeline(prefix, arm)
                clean = replay.inverse(motif, right_entries[-1], arm)
                edit = rng.randrange(width)
                right = prefix + qualify.replace(clean, edit, rng.choice(replay.ALPHABET.replace(clean[edit], "")))
                tapes = [left, right]
                bounds = [{i: (3, 3 + width) for i in range(3, 3 + width)},
                          {i: (6, 6 + width) for i in range(6, 6 + width)}]
                starts = span_at(bounds, 12)
                traces = [replay.literal_rewrite(tape, arm) for tape in tapes]
                anchors = forward_inclusive(tapes, starts, 12, arm)
                open_hits, _, _ = replay.scan(tapes, starts, 12, arm)
                assert sorted(open_hits + closed_anchors(tapes, starts, 12, arm)) == anchors
                hits, _, width13 = longer(tapes, bounds, traces, arm, anchors)
                assert width13 == forward_inclusive(tapes, span_at(bounds, 13), 13, arm)
                truth = screen.Repair(1, 6, 0, 3, edit, int(clean[edit]), motif)
                assert truth in hits
                controls += 1

    closed_prefix = "1234" * 3
    target = closed_prefix + "1"
    tapes = ["2" + target[1:], target]
    bounds = [{i: (0, 13) for i in range(13)} for _ in tapes]
    starts = span_at(bounds, 12)
    closed = closed_anchors(tapes, starts, 12, "fixed")
    repair = screen.Repair(0, 0, 1, 0, 0, 1, closed_prefix)
    assert repair in closed
    hits, _, width13 = longer(tapes, bounds, tapes, "fixed", closed)
    truth = screen.Repair(0, 0, 1, 0, 0, 1, target)
    assert truth in hits and truth in width13
    return {"generated_controls": controls, "closed_twelve_open_thirteen": True}


def grade_packet(bodies, bounds, configurations, direct):
    tapes = ["".join(body) for body in bodies]
    scores = {}
    eye_details = {}
    for mode in MODES[:2]:
        score = run.score(bodies, configurations[mode], mode)
        scores[mode] = run.serialize(score)
        if direct:
            eye_details[str(mode)] = run.literal_receipt(bodies, score, configurations[mode], mode)

    anchors_12 = {}
    length_score = {}
    length_details = {}
    for arm in run.ARMS:
        starts = configurations[12]
        ordinary, _, traces = replay.scan(tapes, starts, 12, arm)
        closed = closed_anchors(tapes, starts, 12, arm)
        anchors = sorted(ordinary + closed)
        extended, details, width13 = longer(tapes, bounds, traces, arm, anchors)
        if direct:
            assert anchors == forward_inclusive(tapes, starts, 12, arm)
            assert width13 == forward_inclusive(tapes, configurations[13], 13, arm)
        anchors_12[arm] = {"nonclosed": len(ordinary), "closed": len(closed),
                           "width13_including_closed": len(width13)}
        length_score[arm] = extended, [], traces
        length_details[arm] = details
    scores["13+"] = run.serialize(length_score)
    eye_details["13+"] = length_details
    return scores, anchors_12, eye_details


def record_scores(scores):
    return [[len(scores[mode][arm]["panel_pairs"]) for arm in run.ARMS] for mode in MODES]


def adjusted_tails(eye, null_draws):
    deltas = [tuple(row[arm] - row[0] for row in packet for arm in (1, 2))
              for packet in [record_scores(eye), *null_draws]]
    rank_map = []
    for column in zip(*deltas):
        counts = Counter(column)
        through = 0
        ranks = {}
        for value in sorted(counts, reverse=True):
            through += counts[value]
            ranks[value] = through
        rank_map.append(ranks)

    ranks = [tuple(rank_map[index][d] for index, d in enumerate(packet)) for packet in deltas]
    minima = list(map(min, ranks))
    stats = {}
    column = 0
    for mode in MODES:
        stats[mode] = {}
        for arm in run.ARMS[1:]:
            eye_rank = ranks[0][column]
            tail = sum(rank <= eye_rank for rank in minima) / len(minima)
            stats[mode][arm] = {"delta": deltas[0][column], "individual_rank": eye_rank,
                                "joint_inclusive_tail": tail,
                                "qualifies": (deltas[0][column] > 0 and tail <= .05 and
                                              len(eye[mode][arm]["specific_disjoint_pairs"]) >= 2)}
            column += 1
    return stats


def main():
    start = perf_counter()
    primary = json.loads((run.OUTPUT / "primary.json").read_text())
    assert primary["null_cap"] is None
    protocol = run.REPORT.read_bytes().split(b"### Follow-up C", 1)[1]
    protocol = protocol.split(b"\n## Results", 1)[0].split(b"\n### Follow-up D", 1)[0].rstrip()
    files = ("screen.py", "replay.py", "run.py", "qualify.py", "lengths.py")
    hashes = {name: run.digest(Path(__file__).with_name(name)) for name in files}
    control = finite_controls()
    bodies, _, runs, hashes_input = run.load()
    assert primary["input_sha256"] == hashes_input
    bounds = pupil_bounds(runs)
    configs = {width: span_at(bounds, width) for width in (10, 11, 12, 13)}
    assert configs[12] == run.starts_of(runs, 12)
    eye, anchors_eye, details_eye = grade_packet(bodies, bounds, configs, True)
    rng = random.Random(run.SEED)
    scores = []
    anchors = []
    for replicate in range(run.REPLICATES):
        shuffled, diagnostics = run.shuffle_runs(bodies, runs, rng)
        assert diagnostics == list(map(tuple, primary["nulls"][replicate]["shuffle"]))
        run.check_shuffle(bodies, shuffled, runs)
        score, rows, _ = grade_packet(shuffled, bounds, configs, replicate < DIRECT_NULLS)
        scores.append(record_scores(score))
        anchors.append(rows)
        if (replicate + 1) % 80 == 0:
            print(f"{replicate + 1} of {run.REPLICATES} null packets checked", flush=True)

    result = {
        "source_sha256": hashes, "protocol_sha256": run.w021.sha256(protocol), "input_sha256": hashes_input,
        "controlled_checks": control, "null_seed": run.SEED, "control_seed": SEED,
        "eye_scores": {str(mode): scores for mode, scores in eye.items()},
        "eye_replay": details_eye, "eye_anchors": anchors_eye,
        "starts_per_width": {width: list(map(len, positions)) for width, positions in configs.items()},
        "null_scores": scores, "null_anchors": anchors,
        "tails": {str(mode): tails for mode, tails in adjusted_tails(eye, scores).items()},
        "additional_directly_checked_nulls": DIRECT_NULLS,
        "elapsed_seconds": perf_counter() - start,
    }
    run.save("lengths.json", result)
    print(json.dumps({"eye": record_scores(eye), "anchors": anchors_eye, "tails": result["tails"]}),
          flush=True)


if __name__ == "__main__":
    main()
