"""One-pupil repairs before the scored span, within the same unmasked run."""

import json
import random
from collections import defaultdict
from pathlib import Path
from time import perf_counter
from typing import NamedTuple

import qualify
import replay
import run
import screen
import sensitivity
import shuffle_models

SEED = 202612042438
DIRECT_NULLS = 24


class UpstreamRepair(NamedTuple):
    edited_panel: int
    edited_start: int
    target_panel: int
    target_start: int
    edit_location: int
    replacement: int
    steps: str
    entry_state: int
    ways: int


def add(states, state, ways, witness):
    if state in states:
        previous_ways, previous_witness = states[state]
        states[state] = previous_ways + ways, min(previous_witness, witness)
    else:
        states[state] = ways, witness


def backward_reachable(raw, start, cursor, actual, table):
    """Independently compose the untouched suffix map, right to left."""
    suffix = tuple(range(len(table)))
    result = {}
    for location in range(cursor - 1, start - 1, -1):
        for replacement, (_, state) in enumerate(table[actual[location]]):
            if replacement != raw[location]:
                add(result, suffix[state], 1, (location, replacement))
        suffix = tuple(suffix[row[raw[location]][1]] for row in table)
    return result


def emit(raw, start, state, table):
    result = []
    for pupil in raw[start:start + 12]:
        step, state = table[state][pupil]
        result.append(str(step))
    return "".join(result)


def scan(tapes, starts, bounds, arm, direct):
    if arm == "fixed":
        return []
    table = screen.TABLES[arm]
    targets = defaultdict(list)
    traces = []
    states = []
    raws = list(map(lambda tape: tuple(map(int, tape)), tapes))
    for panel, (raw, positions) in enumerate(zip(raws, starts)):
        trace, actual = screen.timeline(raw, table)
        trace = "".join(map(str, trace))
        traces.append(trace)
        states.append(actual)
        for start in positions:
            motif = trace[start:start + 12]
            if motif.count("1") != motif.count("3") or motif.count("2") != motif.count("4"):
                targets[motif].append((panel, start))

    hits = []
    for panel, (raw, actual, trace, panel_runs, positions) in enumerate(zip(raws, states, traces, bounds, starts)):
        eligible = set(positions)
        for start, stop in panel_runs:
            reachable = {}
            for cursor in range(start, stop):
                if cursor in eligible:
                    if direct:
                        assert reachable == backward_reachable(raw, start, cursor, actual, table)
                    assert sum(row[0] for row in reachable.values()) == 4 * (cursor - start)
                    original = trace[cursor:cursor + 12]
                    for alternative, (count, (location, replacement)) in reachable.items():
                        if alternative == actual[cursor]:
                            continue
                        steps = emit(raw, cursor, alternative, table)
                        if steps != original:
                            hits.extend(UpstreamRepair(panel, cursor, target, target_start, location,
                                                       replacement, steps, alternative, count)
                                        for target, target_start in targets.get(steps, ())
                                        if target != panel)
                next_reachable = {}
                for state, (count, witness) in reachable.items():
                    add(next_reachable, table[state][raw[cursor]][1], count, witness)
                for replacement, (_, state) in enumerate(table[actual[cursor]]):
                    if replacement != raw[cursor]:
                        add(next_reachable, state, 1, (cursor, replacement))
                reachable = next_reachable
    return sorted(hits)


def literal_postcheck(tapes, arm, hit):
    source = tapes[hit.edited_panel]
    target = tapes[hit.target_panel]
    revised = qualify.replace(source, hit.edit_location, str(hit.replacement))
    assert hit.edit_location < hit.edited_start
    assert revised[hit.edited_start:] == source[hit.edited_start:]
    source_original = replay.literal_rewrite(source, arm)
    source_revised = replay.literal_rewrite(revised, arm)
    target_steps = replay.literal_rewrite(target, arm)
    left = slice(hit.edited_start, hit.edited_start + 12)
    right = slice(hit.target_start, hit.target_start + 12)
    assert source_original[left] != hit.steps
    assert source_revised[left] == target_steps[right] == hit.steps
    source_xy = replay.coordinates(source_revised)[left.start:left.stop + 1]
    target_xy = replay.coordinates(target_steps)[right.start:right.stop + 1]
    shift = {x - y for x, y in zip(source_xy, target_xy)}
    assert len(shift) == 1 and source_xy[0] != source_xy[-1]
    return {"orig_steps": source_original[left], "shared_steps": hit.steps,
            "upstream_edit": [hit.edit_location, source[hit.edit_location], hit.replacement],
            "translation": replay.coordinate_pair(shift.pop()),
            "displacement": replay.coordinate_pair(source_xy[-1] - source_xy[0]),
            "same_state_upstream_edits": hit.ways}


def make_plant(rng, arm):
    for attempt in range(1, 4097):
        left = qualify.draw_digits(rng, 24)
        prefix = qualify.draw_digits(rng, 12)
        index = rng.randrange(12)
        replacement = rng.choice(replay.ALPHABET.replace(prefix[index], ""))
        repaired_prefix = qualify.replace(prefix, index, replacement)
        left_trace = replay.literal_rewrite(left, arm)
        motif = left_trace[12:]
        if replay.coordinates(motif)[-1] == 0j:
            continue
        _, original = replay.lookup_timeline(prefix, arm)
        fixed_trace, corrected = replay.lookup_timeline(repaired_prefix, arm)
        if (original[-1] == corrected[-1] or
                replay.coordinates(fixed_trace)[-1] == replay.coordinates(left_trace[:12])[-1]):
            continue
        right_raw = replay.inverse(motif, corrected[-1], arm)
        right = prefix + right_raw
        if replay.literal_rewrite(right, arm)[12:] == motif:
            continue
        control_position = rng.randrange(12)
        changed = rng.choice(replay.ALPHABET.replace(right_raw[control_position], ""))
        negative = prefix + qualify.replace(right_raw, control_position, changed)
        if not all(qualify.no_doubles(tape) for tape in (left, right, negative, repaired_prefix + right_raw)):
            continue
        _, states = screen.timeline(tuple(map(int, repaired_prefix)), screen.TABLES[arm])
        return (left, right, negative, motif, index, replacement, states[-1], attempt)
    raise RuntimeError(f"upstream control generation capped for {arm}")


def qualify_upstream():
    rng = random.Random(SEED)
    plants = []
    for arm in run.ARMS[1:]:
        for _ in range(12):
            left, right, negative, motif, index, replacement, state, attempts = make_plant(rng, arm)
            starts = [(12,), (12,)]
            bounds = [((0, 24),)] * 2
            positive = scan([left, right], starts, bounds, arm, True)
            controls = scan([left, negative], starts, bounds, arm, True)
            truth = qualify.replace(right, index, replacement)
            assert replay.literal_rewrite(truth, arm)[12:] == motif
            detected = any(hit.edited_panel == 1 and hit.target_panel == 0 and
                           hit.steps == motif and hit.entry_state == state for hit in positive)
            for hit in positive:
                literal_postcheck([left, right], arm, hit)
            for hit in controls:
                literal_postcheck([left, negative], arm, hit)
            plants.append({"arm": arm, "left": left, "one_edit": right, "negative": negative,
                           "planted_edit": [index, replacement], "attempts": attempts,
                           "detected": detected, "negative_hit": bool(controls)})
    positives = sum(row["detected"] for row in plants)
    negatives = sum(row["negative_hit"] for row in plants)
    return {"seed": SEED, "plants": plants, "detected": positives, "negative_matches": negatives,
            "passed": positives >= 18 and negatives <= 2}


def grade(bodies, starts, bounds, direct=False):
    tapes = ["".join(body) for body in bodies]
    repairs = {arm: scan(tapes, starts, bounds, arm, direct) for arm in run.ARMS}
    scored = {arm: (hits, [], []) for arm, hits in repairs.items()}
    return run.serialize(scored), repairs


def main():
    start = perf_counter()
    protocol = run.REPORT.read_bytes().split(b"### Follow-up E", 1)[1]
    protocol = protocol.split(b"\n## Results", 1)[0].rstrip()
    files = ("screen.py", "replay.py", "run.py", "upstream.py", "qualify.py", "shuffle_models.py")
    hashes = {name: run.digest(Path(__file__).with_name(name)) for name in files}
    qualification = qualify_upstream()
    result = {"source_sha256": hashes, "protocol_sha256": run.w021.sha256(protocol),
              "qualification": qualification}
    if not qualification["passed"]:
        run.save("upstream.json", result)
        print("Upstream qualification did not pass", flush=True)
        return
    print(json.dumps({key: qualification[key] for key in ("detected", "negative_matches")}), flush=True)

    bodies, _, runs, inputs = run.load()
    starts = run.starts_of(runs, 12)
    bounds = [tuple((3 * first, 3 * last) for first, last in panel) for panel in runs]
    eye, repairs = grade(bodies, starts, bounds, True)
    tapes = ["".join(body) for body in bodies]
    witnesses = {arm: [{"repair": hit, **literal_postcheck(tapes, arm, hit)} for hit in hits]
                 for arm, hits in repairs.items()}
    references = {}
    for mode, seed, sampler in (("endpoint", run.SEED, run.shuffle_runs),
                                ("bigram", sensitivity.SEED, shuffle_models.shuffle_euler)):
        rng = random.Random(seed)
        maxima = []
        counts = []
        cap = None
        for index in range(run.REPLICATES):
            try:
                shuffled, _ = sampler(bodies, runs, rng)
            except run.ShuffleCap as error:
                cap = str(error)
                break
            run.check_shuffle(bodies, shuffled, runs)
            scores, _ = grade(shuffled, starts, bounds, index < DIRECT_NULLS)
            maxima.append(run.max_delta(scores))
            counts.append([len(scores[arm]["panel_pairs"]) for arm in run.ARMS])
        references[mode] = {"seed": seed, "cap": cap, "null_counts": counts}
        if not cap:
            references[mode]["tails"] = {}
            for arm in run.ARMS[1:]:
                score = eye[arm]
                tail = (1 + sum(value >= score["delta"] for value in maxima)) / (1 + len(maxima))
                references[mode]["tails"][arm] = {
                    "tail": tail, "passes": (score["delta"] > 0 and tail <= .05 and
                                             len(score["specific_disjoint_pairs"]) >= 2)}
        print(f"{mode} control packets scored: {len(maxima)}", flush=True)

    result.update({"input_sha256": inputs, "eye": eye, "literal_eye_witnesses": witnesses,
                   "references": references, "elapsed_seconds": perf_counter() - start})
    run.save("upstream.json", result)


if __name__ == "__main__":
    main()
