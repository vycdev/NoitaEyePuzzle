"""Plant panel-disjoint repeats without changing any run's trigram margins."""

import json
import random
from collections import Counter
from pathlib import Path
from time import perf_counter

import qualify
import replay
import run
import screen

BACKGROUND_SEED = 202612042434
PLACEMENT_SEED = 202612042435
ROUNDS = 80
DOSES = 4
PLACE_CAP = 30_000


def recipient_starts(runs):
    lanes = {phase: [] for phase in range(3)}
    for panel, spans in enumerate(runs):
        for run_start, run_end in spans:
            # The first/last cells are fixed. Leave four movable cells after the span.
            for start in range(3 * (run_start + 1), 3 * (run_end - 5) - run.WIDTH + 1):
                lanes[start % 3].append((panel, start, run_end - 1))
    return lanes


def swap_to_prefix(body, first, available_end, wanted, rng):
    trial = list(body)
    for position, glyph in enumerate(wanted, first):
        if trial[position] == glyph:
            continue
        donors = [index for index in range(position + 1, available_end) if trial[index] == glyph]
        if not donors:
            return None
        donor = rng.choice(donors)
        trial[position], trial[donor] = trial[donor], trial[position]
    return trial


def text_to_trigrams(text):
    assert len(text) % 3 == 0
    return tuple(text[i:i + 3] for i in range(0, len(text), 3))


def implant(bodies, context, used, phase, change_trigger, arm, rng):
    left_panels = tuple(index for index, positions in enumerate(context["starts"])
                        if index not in used and positions)
    right_starts = tuple(allocation for allocation in context["recipients"][phase]
                         if allocation[0] not in used)
    if not right_starts or len(left_panels) < 2:
        return None, 0

    tapes, traces, entries, coordinates = context["paths"]

    for attempt in range(1, PLACE_CAP + 1):
        right, right_start, available_end = rng.choice(right_starts)
        left = rng.choice(tuple(panel for panel in left_panels if panel != right))
        left_start = rng.choice(context["starts"][left])
        left_stop = left_start + run.WIDTH
        right_stop = right_start + run.WIDTH
        right_entry = entries[right][right_start]
        if (right_entry[1] == entries[left][left_start][1] or
                coordinates[right][right_start] == coordinates[left][left_start] or
                coordinates[left][left_start] == coordinates[left][left_stop]):
            continue

        motif = traces[left][left_start:left_stop]
        clean = replay.inverse(motif, right_entry, arm)
        first = right_start // 3
        last = (right_stop + 2) // 3
        prefix = tapes[right][3 * first:right_start]
        suffix = tapes[right][right_stop:3 * last]
        clean_trigrams = text_to_trigrams(prefix + clean + suffix)
        if not all(glyph in context["alphabet"] for glyph in clean_trigrams):
            continue
        inventory = Counter(bodies[right][first:available_end])
        if sum((Counter(clean_trigrams) - inventory).values()) > 1:
            continue

        _, carriers = replay.lookup_timeline(clean, arm, right_entry)
        edits = [(i, new)
                 for i, raw in enumerate(clean)
                 for new in replay.ALPHABET
                 if new != raw and (qualify.trigger(arm, carriers[i][1], raw) !=
                                    qualify.trigger(arm, carriers[i][1], new)) == change_trigger]
        rng.shuffle(edits)
        for index, changed in edits:
            observed = qualify.replace(clean, index, changed)
            wanted = text_to_trigrams(prefix + observed + suffix)
            if Counter(wanted) - inventory:
                continue
            trial = swap_to_prefix(bodies[right], first, available_end, wanted, rng)
            assert trial is not None
            if (not run.legal(trial) or
                    not run.legal([trial[first - 1], *clean_trigrams, trial[last]])):
                continue
            assert tuple(trial[first:last]) == wanted
            assert trial[:first] == list(bodies[right][:first])
            bodies[right] = tuple(trial)
            return screen.Repair(right, right_start, left, left_start, index,
                                 int(clean[index]), motif), attempt
    return None, PLACE_CAP


def event_score(bodies, starts, arm, expected, null_maxima):
    scored = run.score(bodies, starts, run.WIDTH)
    assert all(plant in scored[arm][0] for plant in expected)
    pair_sets = [screen.panel_pairs(scored[a][0]) for a in run.ARMS]
    counts = list(map(len, pair_sets))
    disjoint = [len(screen.disjoint_pairs(pairs - pair_sets[0])) for pairs in pair_sets[1:]]
    tails = [(1 + sum(value >= count - counts[0] for value in null_maxima)) /
             (1 + len(null_maxima)) for count in counts[1:]]
    passes = [count > counts[0] and tail <= .05 and matching >= 2
              for count, tail, matching in zip(counts[1:], tails, disjoint)]
    return {"panel_counts": counts, "disjoint": disjoint, "tails": tails, "passes": passes}


def run_background(original, runs, starts, recipients, alphabet, arm, change_trigger,
                   trial, background_rng, placement_rng, null_maxima):
    background, diagnostics = run.shuffle_runs(original, runs, background_rng)
    run.check_shuffle(original, background, runs)
    scored = event_score(background, starts, arm, [], null_maxima)
    result = {"round": trial, "arm": arm, "trigger_status_changed": change_trigger,
              "background_moved_cells": sum(moved for _, moved in diagnostics),
              "doses": [scored]}
    tapes = ["".join(body) for body in background]
    traces, entries = zip(*(replay.lookup_timeline(tape, arm) for tape in tapes))
    coordinates = [replay.coordinates(trace) for trace in traces]
    context = {"paths": (tapes, traces, entries, coordinates), "starts": starts,
               "recipients": recipients, "alphabet": alphabet}
    planted = list(background)
    used = set()
    truth = []
    for dose in range(DOSES):
        phase = (trial + dose) % 3
        hit, proposals = implant(planted, context, used, phase, change_trigger, arm, placement_rng)
        if hit is None:
            result["failed_dose"] = dose + 1
            result["failed_phase"] = phase
            result["failed_proposals"] = proposals
            break
        truth.append(hit)
        used.update((hit.edited_panel, hit.target_panel))
        run.check_shuffle(background, planted, runs)
        scored = event_score(planted, starts, arm, truth, null_maxima)
        proof = replay.verify_repair(["".join(body) for body in planted], run.WIDTH, arm, hit)
        scored.update({"planted": hit, "proposals": proposals, "phase": phase,
                       "suffix_steps_affected": proof["changed_steps_after_edit"]})
        result["doses"].append(scored)
    return result


def summarize(rows):
    summaries = []
    for arm in run.ARMS[1:]:
        arm_index = run.ARMS[1:].index(arm)
        for triggered in (True, False):
            stratum = [row for row in rows
                       if row["arm"] == arm and row["trigger_status_changed"] == triggered]
            levels = []
            for dose in range(DOSES + 1):
                realized = [row["doses"][dose] for row in stratum if len(row["doses"]) > dose]
                levels.append({"dose": dose, "backgrounds": len(stratum),
                               "realized": len(realized),
                               "registered_passes": sum(row["passes"][arm_index] for row in realized),
                               "other_arm_passes": sum(row["passes"][1 - arm_index] for row in realized),
                               "any_passes": sum(any(row["passes"]) for row in realized),
                               "fixed_support": sum(row["panel_counts"][0] > 0 for row in realized)})
            placements = [dose for row in stratum for dose in row["doses"][1:]]
            summary = {
                "arm": arm, "trigger_status_changed": triggered, "levels": levels,
                "recipient_panels": dict(Counter(run.PANELS[entry["planted"][0]] for entry in placements)),
                "source_panels": dict(Counter(run.PANELS[entry["planted"][2]] for entry in placements)),
                "pupil_phases": dict(Counter(entry["phase"] for entry in placements)),
                "failed_by_dose": dict(Counter(row["failed_dose"] for row in stratum if "failed_dose" in row)),
                "suffix_effects": dict(Counter(entry["suffix_steps_affected"] for entry in placements)),
            }
            summaries.append(summary)
    return summaries


def main():
    start = perf_counter()
    primary = json.loads((run.OUTPUT / "primary.json").read_text())
    assert primary["null_cap"] is None
    null_maxima = [run.max_delta(row["scores"]) for row in primary["nulls"]]
    protocol = run.REPORT.read_bytes().split(b"### Follow-up B", 1)[1]
    protocol = protocol.split(b"\n## Results", 1)[0].split(b"\n### Follow-up C", 1)[0].rstrip()
    files = ("screen.py", "replay.py", "qualify.py", "run.py", "power.py")
    hashes = {name: run.digest(Path(__file__).with_name(name)) for name in files}
    original, _, runs, inputs = run.load()
    assert primary["input_sha256"] == inputs
    starts = run.starts_of(runs, run.WIDTH)
    recipients = recipient_starts(runs)
    alphabet = {trigram for body in original for trigram in body}
    background_rng = random.Random(BACKGROUND_SEED)
    placement_rng = random.Random(PLACEMENT_SEED)
    rows = []
    with (run.OUTPUT / "power_cases.jsonl").open("x", encoding="utf-8") as handle:
        for index in range(ROUNDS):
            for arm in run.ARMS[1:]:
                for trigger_class in (True, False):
                    row = run_background(original, runs, starts, recipients, alphabet, arm, trigger_class,
                                         index, background_rng, placement_rng, null_maxima)
                    rows.append(row)
                    handle.write(json.dumps(row, separators=(",", ":"), sort_keys=True) + "\n")
                    handle.flush()
            if (index + 1) % 10 == 0:
                print(f"{len(rows)} backgrounds, {sum(len(row['doses']) for row in rows)} scored packets",
                      flush=True)

    result = {"source_sha256": hashes, "protocol_sha256": run.w021.sha256(protocol),
              "input_sha256": inputs, "background_seed": BACKGROUND_SEED,
              "placement_seed": PLACEMENT_SEED, "strata": summarize(rows),
              "elapsed_seconds": perf_counter() - start, "packet_count": sum(len(r["doses"]) for r in rows),
              "cases_sha256": run.digest(run.OUTPUT / "power_cases.jsonl")}
    run.save("power.json", result)


if __name__ == "__main__":
    main()
