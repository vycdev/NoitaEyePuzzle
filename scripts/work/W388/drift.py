"""Audit early charter-span drift and one aligned clock slip under an arbitrary rotor."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import groupby
import json
from math import lcm
from random import Random
from time import perf_counter

from cycles import PARTITIONS, clock_emission, direct_pair_replay, local_domains, orbit
from cycles import permutation, replay_location, residue_domains, same_shape
from replay import load_physical, pattern, reconstitute
from run import revalue
from screen import GLYPHS, MAXIM, PANEL_NAMES, RANK, RESULTS, WIDTHS, WORK
from screen import branch_labels, digest, freeze_digest, load_csv


SEED = 2026120538806
SIZE = len(GLYPHS)
MAX_START = 32
WALL_CAP = 600


@dataclass(frozen=True)
class Edit:
    mode: str
    skip: int = -1

    def alignment(self):
        for left in range(len(MAXIM)):
            if self.mode == "omitted" and left == self.skip:
                continue
            right = left
            if self.mode == "extra":
                right += left >= self.skip
            elif self.mode == "omitted":
                right -= left > self.skip
            yield left, right


EDITS = (Edit("intact"), *(Edit("extra", i) for i in range(1, len(MAXIM))),
         *(Edit("omitted", i) for i in range(len(MAXIM))))


def equality_pieces(edit):
    return tuple(tuple(clocks) for _, clocks in groupby(edit.alignment(), key=lambda pair: pair[1] - pair[0]))


def glyph_pieces(panel, start, pieces, side):
    return tuple(tuple(panel[start + pair[side] + 1].glyph for pair in chunk) for chunk in pieces)


def signatures(chunks):
    return tuple(pattern(chunk) for chunk in chunks)


def aligns(left, right):
    assert [len(chunk) for chunk in left] == [len(chunk) for chunk in right]
    return all(same_shape(l, r) for l, r in zip(left, right))


def points(panel, width, maxim_start, edit, side):
    rank = tuple((panel[t+1].glyph, letter, t, side) for t, letter in enumerate(RANK, width))
    if side == 0:
        maxim = tuple((panel[t+1].glyph, name, t, 0) for t, name in enumerate(MAXIM, maxim_start))
    else:
        maxim = tuple((panel[maxim_start + j + 1].glyph, MAXIM[i], maxim_start + j, 1)
                      for i, j in edit.alignment())
    return rank + maxim


def different_cell(values):
    for i, glyph in enumerate(values):
        if glyph in values[:i]:
            return i, next(g for g in GLYPHS if g not in values)
    return 1, values[0]


def qualification(panels, coordinates, shapes):
    rng = Random(SEED)
    controls = []
    for mode in ("intact", "extra", "omitted"):
        options = [edit for edit in EDITS if edit.mode == mode]
        for k in range(12):
            edit = options[(k * 7) % len(options)]
            partition = PARTITIONS[k % len(PARTITIONS)]
            p = permutation(partition, rng)
            q = rng.randrange(lcm(*partition))
            chart = dict(zip(sorted(set(RANK + MAXIM)), rng.sample(GLYPHS, len(set(RANK + MAXIM)))))
            panel_ids = (k % len(panels), (k + 3) % len(panels))
            covered = []
            emitted = []
            width_left = WIDTHS[k % len(WIDTHS)]
            widths = (width_left, WIDTHS[(k + 1) % len(WIDTHS)])
            pieces = equality_pieces(edit)
            starts = tuple(rng.randint(width + len(RANK), MAX_START) for width in widths)
            for side, (i, start, width) in enumerate(zip(panel_ids, starts, widths)):
                glyphs = [panels[i][0].glyph, 66, 5] + rng.choices(GLYPHS, k=len(panels[i]) - 3)
                for t, letter in enumerate(RANK, width):
                    glyphs[t+1] = clock_emission(p, chart[letter], t + side * q)
                if side == 0:
                    locations = enumerate(range(len(MAXIM)))
                else:
                    locations = edit.alignment()
                for j, offset in locations:
                    t = start + offset
                    glyphs[t+1] = clock_emission(p, chart[MAXIM[j]], t + side * q)
                packet = tuple(revalue(cell, g) for cell, g in zip(panels[i], glyphs))
                physical = reconstitute(packet, coordinates[i], shapes[i])
                observations = points(physical, width, start, edit, side)
                for g, c, t, _ in observations:
                    path = (t + side * q) % len(orbit(p, g))
                    assert replay_location(p, g, path) == chart[c]
                covered.extend(observations)
                emitted.append(physical)

            lhs, rhs = [glyph_pieces(panel, start, pieces, side)
                        for side, (panel, start) in enumerate(zip(emitted, starts))]
            assert aligns(lhs, rhs) and signatures(lhs) == signatures(rhs)
            domains = residue_domains(covered, SIZE, True)
            assert domains == direct_pair_replay(covered, SIZE)
            for glyphs, states in domains.items():
                period = len(orbit(p, glyphs[0]))
                assert (period, q % period) in states
            which = max(range(len(pieces)), key=lambda idx: len(pieces[idx]))
            offset, replacement = different_cell(rhs[which])
            raw = starts[1] + pieces[which][offset][1] + 1
            right = list(emitted[1])
            right[raw] = revalue(right[raw], replacement)
            i = panel_ids[1]
            mutant = reconstitute(tuple(right), coordinates[i], shapes[i])
            changed = glyph_pieces(mutant, starts[1], pieces, 1)
            assert not aligns(lhs, changed) and signatures(lhs) != signatures(changed)
            controls.append({"mode": mode, "skip": edit.skip, "widths": widths, "starts": starts,
                             "partition": partition, "phase": q, "mutant_body_cell": raw - 1})
    return controls


def window_catalog(panels):
    return tuple((i, t) for i in range(len(panels)) for t in range(min(WIDTHS) + len(RANK), MAX_START + 1))


def rank_options(panel, maxim_start):
    return {width: tuple(panel[t+1].glyph for t in range(width, width + len(RANK)))
            for width in WIDTHS if width + len(RANK) <= maxim_start}


def reference_alignment(edit):
    if edit.mode == "extra":
        return [
            (list(range(edit.skip)), list(range(edit.skip))),
            (list(range(edit.skip, len(MAXIM))), list(range(edit.skip+1, len(MAXIM)+1))),
        ]
    if edit.mode == "omitted":
        return [
            (list(range(edit.skip)), list(range(edit.skip))),
            (list(range(edit.skip+1, len(MAXIM))), list(range(edit.skip, len(MAXIM)-1))),
        ]
    return [(list(range(len(MAXIM))), list(range(len(MAXIM))))]


def brute_donors(physical, windows, held, edit, branches):
    targets = reference_alignment(edit)
    panel, start = held
    result = set()
    for i, a in windows:
        if branches[i] == branches[panel]:
            continue
        for left, right in targets:
            donor = tuple(physical[i][a + off + 1].glyph for off in left)
            test = tuple(physical[panel][start + off + 1].glyph for off in right)
            if any((x == y) != (u == v)
                   for k, (x, u) in enumerate(zip(donor, test))
                   for y, v in zip(donor[:k], test[:k])):
                break
        else:
            result.add((i, a))
    return result


def census(panels, physical, began):
    _, branches = branch_labels(panels)
    assert branches == branch_labels(physical)[1]
    windows = window_catalog(panels)
    denominator = sum(len(rank_options(panels[i], a)) * len(rank_options(panels[j], b))
                      for i, a in windows for j, b in windows if branches[i] != branches[j])
    rng = Random(SEED + 1)
    audit = {edit: set() for edit in EDITS}
    for edit, held in rng.sample([(e, w) for e in EDITS[1:] for w in windows], 192):
        audit[edit].add(held)
    audit[EDITS[0]].update(windows)
    counts, records, qualified = defaultdict(Counter), [], []
    cached_local = {}
    completed_edits = 0

    for edit in EDITS:
        if perf_counter() - began > WALL_CAP:
            break
        pieces = equality_pieces(edit)
        indexed = defaultdict(list)
        count = counts[edit.mode]
        count["tested_rank_and_start_pairs"] += denominator
        donor_pieces = {key: glyph_pieces(panels[key[0]], key[1], pieces, 0) for key in windows}
        for key, chunks in donor_pieces.items():
            indexed[signatures(chunks)].append(key)
        for j, b in windows:
            if perf_counter() - began > WALL_CAP:
                return counts, records, qualified, completed_edits, False
            right = glyph_pieces(panels[j], b, pieces, 1)
            assert right == glyph_pieces(physical[j], b, pieces, 1)
            donors = {key for key in indexed[signatures(right)] if branches[key[0]] != branches[j]}
            if (j, b) in audit[edit]:
                assert donors == brute_donors(physical, windows, (j, b), edit, branches)
                count["brute_replay_windows"] += 1
            count["maxim_shape_window_pairs"] += len(donors)
            for i, a in sorted(donors):
                assert aligns(donor_pieces[i, a], right)
                assert donor_pieces[i, a] == glyph_pieces(physical[i], a, pieces, 0)
                for x, rank_a in rank_options(panels[i], a).items():
                    for y, rank_b in rank_options(panels[j], b).items():
                        if not same_shape(rank_a, rank_b):
                            continue
                        count["both_shapes"] += 1
                        ka, kb = (i, a, x), (j, b, y, edit)
                        left = points(physical[i], x, a, EDITS[0], 0)
                        held = points(physical[j], y, b, edit, 1)
                        for key, rows in ((ka, left), (kb, held)):
                            if key not in cached_local:
                                local = tuple((g, c, t, 0) for g, c, t, _ in rows)
                                cached_local[key] = all(local_domains(local, SIZE).values())
                        state = {"mode": edit.mode, "skip": edit.skip, "train": (PANEL_NAMES[i], x, a),
                                 "holdout": (PANEL_NAMES[j], y, b),
                                 "local_donor": cached_local[ka], "local_holdout": cached_local[kb]}
                        records.append(state)
                        if not cached_local[ka] or not cached_local[kb]:
                            continue
                        count["both_local"] += 1
                        domains = residue_domains(left + held, SIZE, True)
                        assert domains == direct_pair_replay(left + held, SIZE)
                        free = all(domains.values())
                        common = all(any(q == 0 for _, q in values) for values in domains.values())
                        count["free_phase"] += free
                        count["common_reset"] += common
                        state["empty_components"] = [glyphs for glyphs, values in domains.items() if not values]
                        state["common_reset"] = common
                        if free:
                            qualified.append(state)
        completed_edits += 1
    return counts, records, qualified, completed_edits, completed_edits == len(EDITS)


def main():
    before = perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    indexed = load_csv()
    physical, coordinates, shapes = load_physical()
    assert indexed == physical
    controls = qualification(physical, coordinates, shapes)
    counts, records, survivors, completed, done = census(indexed, physical, before)
    receipt = {"started_utc": args.started_utc, "seconds": perf_counter() - before,
               "freeze_sha256": freeze_digest("drift_freeze.md"), "control_seed": SEED,
               "controls": controls, "counts": counts, "completed_edits": completed, "done": done,
               "shape_candidates": records, "component_survivors": survivors}
    path = RESULTS / "drift.json"
    payload = json.dumps(receipt, separators=(",", ":"), indent=None) + "\n"
    if len(payload.encode("utf-8")) >= 1024**2:
        (WORK / "drift_full.json").write_text(payload, encoding="utf-8")
        del receipt["shape_candidates"]
        receipt["bulk_sha256"] = digest(WORK / "drift_full.json")
        payload = json.dumps(receipt, indent=2) + "\n"
    path.write_text(payload, encoding="utf-8")
    print("seconds", receipt["seconds"], "controls", len(controls), "complete", done,
          "edits", completed, "survivors", len(survivors))
    for mode, counts in counts.items():
        print(mode, dict(counts))


if __name__ == "__main__":
    main()
