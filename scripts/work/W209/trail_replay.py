"""Verify physical first-order margins and exhaust the held-out coverage orbit."""

import itertools
import json
import math
import time
from collections import Counter

import replay


def unmasked_runs(words, walls):
    out = []
    for body, (word, banned) in enumerate(zip(words, walls)):
        barriers = [-1] + sorted(banned) + [len(word)]
        for before, after in zip(barriers, barriers[1:]):
            if after > before + 1:
                out.append((body, before + 1, after))
    return out


def counts(word):
    return Counter(zip(word[:-1], word[1:]))


def exact_paths(word, cap=1_000_000):
    margin = counts(word)
    alternatives = {x: sorted({y for a, y in margin if a == x}) for x in set(word)}
    current = [word[0]]
    accepted = []
    visits = 0

    def backtrack():
        nonlocal visits
        visits += 1
        if visits > cap:
            raise TimeoutError("held-run exact coverage state cap")
        tail = current[-1]
        if len(current) == len(word):
            if tail == word[-1]:
                accepted.append(current.copy())
            return
        for successor in alternatives[tail]:
            edge = (tail, successor)
            if margin[edge]:
                margin[edge] -= 1
                current.append(successor)
                backtrack()
                current.pop()
                margin[edge] += 1

    backtrack()
    return accepted, visits


def coverage_orbit(words, walls, record):
    choices = []
    visits = 0
    layouts = []
    for b, start, stop, support in record["runs"]:
        if b >= 6:
            paths, states = exact_paths(words[b][start:stop])
            assert len(paths) == support
            visits += states
            choices.append(paths)
            layouts.append((b, start, stop))
    possible_packets = math.prod(map(len, choices))
    if possible_packets > 4096:
        raise TimeoutError("held coverage Cartesian product cap")
    unconditional = Counter()
    original_menu = replay.catalog(
        rows := replay.observations(words, walls), replay.group_rows(rows)
    )
    train_eligible = Counter()
    for parts in itertools.product(*choices):
        trial = [w.copy() for w in words]
        for (panel, start, stop), run in zip(layouts, parts):
            trial[panel][start:stop] = run
        masks = {}
        for panel, _, pred, glyph, _ in replay.observations(trial, walls):
            if panel < 6:
                continue
            for d, digit in enumerate(replay.base5(pred)):
                key = (glyph, d)
                if key not in masks:
                    masks[key] = [set(), set(), set()]
                masks[key][panel - 6].add(int(digit >= 2))
        viable = {key for key, participants in masks.items() if sum(len(arms) == 2 for arms in participants) >= 2}
        unconditional[len(viable)] += 1
        train_eligible[len(viable.intersection(original_menu))] += 1
    return {
        "packets": possible_packets, "held_run_supports": list(map(len, choices)),
        "recursive_states": visits, "all249_viable_histogram": unconditional,
        "original_menu_viable_histogram": train_eligible,
    }


def reference_audit(record, original, walls, expected):
    stage, case = record["stage"], record["case"]
    stem = f"trail{stage}_case{case:02d}"
    saved = replay.load_json(replay.RAW / f"{stem}.json")["references"]
    data = (replay.RAW / f"{stem}.bin").read_bytes()
    assert len(saved) == 399 and len(data) == 399 * sum(map(len, original))
    layout = unmasked_runs(original, walls)
    assert layout == [tuple(row[:3]) for row in record["runs"]]
    reference_margins = [counts(original[b][a:z]) for b, a, z in layout]
    starts = list(itertools.accumulate([0, *map(len, original)]))
    fixed = [[(i, original[b][i]) for i in marks] for b, marks in enumerate(walls)]
    rows = replay.observations(original, walls)
    observed_menu = replay.catalog(rows, replay.group_rows(rows))
    observed = replay.replay_score(observed_menu, [r[4] for r in rows], detail=True)
    replay.verify_observed(expected, observed, observed_menu, rows)
    exact_hits = replication = capable = 0
    max_error = 0.0
    for rep, (choice, total, replicate, both_arms) in enumerate(saved):
        offset = rep * starts[-1]
        packet = [data[offset + lo:offset + hi] for lo, hi in zip(starts, starts[1:])]
        for panel, fixed_values in enumerate(fixed):
            assert all(packet[panel][cell] == glyph for cell, glyph in fixed_values)
        for (panel, a, z), margin in zip(layout, reference_margins):
            word = packet[panel]
            assert (word[a], word[z - 1]) == (original[panel][a], original[panel][z - 1])
            assert counts(word[a:z]) == margin
        rows = replay.observations(packet, walls)
        menu = replay.catalog(rows, replay.group_rows(rows))
        selected, score, repeated, details = replay.replay_score(menu, [r[4] for r in rows], detail=True)
        assert selected == choice and repeated == replicate
        assert details.get("both_arms", []) == both_arms
        assert (score is None) == (total is None)
        if score is not None:
            error = abs(replay.log_ratio(score) - total)
            assert error < replay.EPS
            max_error = max(max_error, error)
            if observed[1] is not None:
                exact_hits += score >= observed[1]
        replication += repeated
        capable += sum(both_arms) >= 2
    assert replication == record["null_replication"] and capable == record["null_replication_capable"]
    if observed[1] is not None:
        assert exact_hits == record["null_hits"] and (1 + exact_hits) / 400 == record["p"]
    return max_error, len(layout) * len(saved), len(saved)


def main():
    started = time.monotonic()
    main_record = replay.load_json(replay.OUT / "trails.json")
    eye = replay.load_json(replay.OUT / "eyes.json")["observed"]
    plants = replay.load_json(replay.OUT / "controls.json")["cases"]
    physical, _ = replay.physical_words()
    walls = replay.physical_geometry(physical)
    try:
        orbit = coverage_orbit(physical, walls, main_record["cases"][0])
    except TimeoutError as cap:
        orbit = {"status": "UNKNOWN", "reason": str(cap)}
    errors = []
    margins = references = 0
    for record in main_record["cases"]:
        stage, case = record["stage"], record["case"]
        if stage == 40:
            words, expected = physical, eye
        else:
            stem = f"stage{stage - 31}_case{case:02d}"
            words = replay.load_json(replay.RAW / f"{stem}.json")["words"]
            expected = plants[case]["merged" if stage == 42 else "switched"]
        error, runs, frames = reference_audit(record, words, walls, expected)
        errors.append(error)
        margins += runs
        references += frames
    result = {
        "references": references, "run_margins": margins, "held_coverage_orbit": orbit,
        "max_exact_log_error": max(errors), "seconds": time.monotonic() - started,
    }
    (replay.OUT / "replay_trails.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)


if __name__ == "__main__":
    main()
