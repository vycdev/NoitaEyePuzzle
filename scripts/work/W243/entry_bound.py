"""Upper bound on a one-leg upstream disturbance with an unchanged raw span."""

import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

import entry_alias
import replay
import run
import screen
import sensitivity
import shuffle_models
import upstream

SEED = 202612042439


def state_number(entry, arm):
    order, labeling = entry
    return int(order[0] if arm == "pinned" else labeling[0])


def is_open(motif):
    return motif.count("1") != motif.count("3") or motif.count("2") != motif.count("4")


def inverse_search(tapes, starts, arm):
    targets = defaultdict(list)
    raw_windows = defaultdict(list)
    entries = entry_alias.STATES[arm]
    for panel, (tape, positions) in enumerate(zip(tapes, starts)):
        trace, states = replay.lookup_timeline(tape, arm)
        for start in positions:
            motif = trace[start:start + 12]
            if is_open(motif):
                targets[motif].append((panel, start))
            raw_windows[tape[start:start + 12]].append((panel, start, motif, states[start]))

    hits = []
    for motif, locations in targets.items():
        for entry in entries:
            implied = replay.inverse(motif, entry, arm)
            for panel, start, original, actual in raw_windows.get(implied, ()):
                if entry != actual and original != motif:
                    hits.extend((panel, start, target, target_start, state_number(entry, arm), motif)
                                for target, target_start in locations if panel != target)
    return sorted(hits)


def forward_search(tapes, starts, arm):
    table = screen.TABLES[arm]
    targets = defaultdict(list)
    windows = []
    for panel, (tape, positions) in enumerate(zip(tapes, starts)):
        raw = tuple(map(int, tape))
        steps, states = screen.timeline(raw, table)
        for start in positions:
            motif = tuple(steps[start:start + 12])
            window = (panel, start, tuple(raw[start:start + 12]), states[start], motif)
            windows.append(window)
            if screen.net_displacement(motif) != (0, 0):
                targets[motif].append((panel, start))

    hits = []
    for panel, start, raw, actual, original in windows:
        for entry in range(len(table)):
            if entry == actual:
                continue
            emitted = []
            state = entry
            for pupil in raw:
                step, state = table[state][pupil]
                emitted.append(step)
            motif = tuple(emitted)
            if motif != original:
                hits.extend((panel, start, target, target_start, entry, "".join(map(str, motif)))
                            for target, target_start in targets.get(motif, ()) if panel != target)
    return sorted(hits)


def scan(tapes, starts, arm):
    matches = inverse_search(tapes, starts, arm)
    assert matches == forward_search(tapes, starts, arm)
    return matches


def qualification():
    rng = random.Random(SEED)
    plants = []
    for arm in run.ARMS[1:]:
        for _ in range(12):
            left, right, negative, motif, edit, replacement, state, attempts = upstream.make_plant(rng, arm)
            truth = (1, 12, 0, 12, state, motif)
            positive = scan([left, right], [(12,), (12,)], arm)
            controls = scan([left, negative], [(12,), (12,)], arm)
            plants.append({"arm": arm, "truth": truth, "detected": truth in positive, "negative": bool(controls),
                           "left": left, "right": right, "control": negative, "edit": [edit, replacement],
                           "attempts": attempts})
    hits = sum(row["detected"] for row in plants)
    negatives = sum(row["negative"] for row in plants)
    return {"plants": plants, "detected": hits, "negative_matches": negatives,
            "passed": hits >= 18 and negatives <= 2}


def score_packet(bodies, starts):
    tapes = ["".join(body) for body in bodies]
    repairs = {arm: scan(tapes, starts, arm) for arm in run.ARMS}
    pairs = {arm: {tuple(sorted((p, q))) for p, _, q, _, _, _ in hits}
             for arm, hits in repairs.items()}
    return {arm: len(found) for arm, found in pairs.items()}, repairs


def witness_proofs(bodies, matches):
    tapes = ["".join(body) for body in bodies]
    rows = {}
    for arm, hits in matches.items():
        rows[arm] = []
        for panel, start, target, target_start, state, motif in hits:
            raw = tapes[panel][start:start + 12]
            entry, = (value for value in entry_alias.STATES[arm] if state_number(value, arm) == state)
            alternative = replay.lookup_timeline(raw, arm, entry)[0]
            target_path = replay.literal_rewrite(tapes[target], arm)[target_start:target_start + 12]
            assert alternative == target_path == motif and is_open(motif)
            assert replay.coordinates(alternative) == replay.coordinates(target_path)
            rows[arm].append({"source": [run.PANELS[panel], start], "target": [run.PANELS[target], target_start],
                              "state": state, "steps": motif, "raw_span": raw,
                              "relative_path": [replay.coordinate_pair(p) for p in replay.coordinates(motif)]})
    return rows


def main():
    start = perf_counter()
    protocol = run.REPORT.read_bytes().split(b"### Follow-up F", 1)[1]
    protocol = protocol.split(b"\n## Limits", 1)[0].rstrip()
    files = ("screen.py", "replay.py", "run.py", "shuffle_models.py", "upstream.py", "entry_alias.py", "entry_bound.py")
    hashes = {name: run.digest(Path(__file__).with_name(name)) for name in files}
    tests = qualification()
    result = {"source_sha256": hashes, "protocol_sha256": run.w021.sha256(protocol),
              "control_seed": SEED, "qualification": tests}
    if not tests["passed"]:
        run.save("entry_bound.json", result)
        print("Entry bound qualification did not pass", flush=True)
        return
    print(json.dumps({key: tests[key] for key in ("detected", "negative_matches")}), flush=True)

    bodies, _, runs, inputs = run.load()
    starts = run.starts_of(runs, 12)
    eye, matches = score_packet(bodies, starts)
    proofs = witness_proofs(bodies, matches)
    references = {}
    for mode, seed, sampler in (("endpoint", run.SEED, run.shuffle_runs),
                                ("bigram", sensitivity.SEED, shuffle_models.shuffle_euler)):
        rng = random.Random(seed)
        maxima = []
        counts = []
        cap = None
        for _ in range(run.REPLICATES):
            try:
                shuffled, _ = sampler(bodies, runs, rng)
            except run.ShuffleCap as error:
                cap = str(error)
                break
            run.check_shuffle(bodies, shuffled, runs)
            scores, _ = score_packet(shuffled, starts)
            assert scores["fixed"] == 0
            counts.append([scores[arm] for arm in run.ARMS])
            maxima.append(max(scores.values()))
        references[mode] = {"seed": seed, "maxima_histogram": dict(Counter(maxima)), "cap": cap,
                            "null_pair_counts": counts}
        if not cap:
            references[mode]["tails"] = {arm: (1 + sum(value >= eye[arm] for value in maxima)) /
                                         (1 + len(maxima)) for arm in run.ARMS[1:]}
        print(f"{mode} control packets scored: {len(maxima)}", flush=True)
    result.update({"input_sha256": inputs, "eye": eye, "eye_witnesses": proofs,
                   "references": references, "elapsed_seconds": perf_counter() - start})
    run.save("entry_bound.json", result)


if __name__ == "__main__":
    main()
