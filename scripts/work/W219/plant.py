"""Generate fresh constrained W149 plants and eligibility-matched rivals."""
import itertools
from hashlib import sha256
from random import Random
from time import perf_counter

import shared as s
from opaque import CUTS, OPTIONS, PROTECT, OpaqueSource
from generate import Prefix, shape


ROLES = ("chart", "trace", "emit", "swap", "rotation")


class ScheduledSource(OpaqueSource):
    def extend_scheduled(self, prefix, length, siblings=(), holdout=False):
        phase = self.phase
        aligned_stop = length - (length - phase) % 3
        last_shared = len(prefix.labels)
        finish_shared = last_shared + (phase - last_shared) % 3
        scheduled_stop = phase + 3 * s.WINDOW_TRIPLETS if holdout else finish_shared
        classes, stream = list(prefix.classes), list(prefix.labels)
        missing = prefix.missing
        for pos in range(last_shared, length):
            if phase <= pos < aligned_stop or (pos >= phase and length in CUTS):
                index, offset = divmod(pos - phase, 3)
                partial = tuple(classes[pos - offset:pos])
                choices = OPTIONS[missing]
                if pos < scheduled_stop or length in CUTS:
                    choices = [(triple, weight) for triple, weight in choices
                               if (len(set(triple)) == 2) == (index in s.ENDPOINTS)]
                weights = [0, 0, 0]
                for triple, weight in choices:
                    if triple[:offset] == partial:
                        weights[triple[offset]] += weight
                pick = self.trace_rng.randrange(sum(weights))
                for cls, weight in enumerate(weights):
                    if pick < weight:
                        break
                    pick -= weight
                if offset == 2 and len(set((*partial, cls))) == 2:
                    missing = 3 - sum(set((*partial, cls)))
            else:
                cls = self.trace_rng.randrange(3)
            excluded = {stream[-1]} if stream else set()
            if pos == last_shared:
                excluded.update(siblings)
            classes.append(cls)
            stream.append(self.draw(cls, excluded))
        return Prefix(tuple(stream), tuple(classes), missing)

    def construct(self):
        short, middle, long = CUTS
        root = self.extend_scheduled(Prefix(), short)
        medium_starts, bodies = [], [None] * len(s.LENGTHS)
        for first, second, held in s.GROUPS:
            medium = self.extend_scheduled(root, middle, medium_starts)
            medium_starts.append(medium.labels[short])
            head = self.extend_scheduled(medium, long)
            bodies[second] = self.extend_scheduled(medium, s.LENGTHS[second], [head.labels[middle]])
            bodies[first] = self.extend_scheduled(head, s.LENGTHS[first])
            bodies[held] = self.extend_scheduled(head, s.LENGTHS[held], [bodies[first].labels[long]], True)
        return bodies


def seed_set(case, attempt, cohort="main"):
    return [int.from_bytes(sha256(f"W219/{cohort}/{case}/{attempt}/{role}".encode()).digest()[:8], "big")
            for role in ROLES]


def roles(body, chart, phase):
    return [shape(tuple(chart[label] for label in triple)) for triple in s.triplets(body, phase)]


def broken(rows):
    return [index for index, (left, right) in enumerate(s.PAIRS)
            if rows[left][1] != rows[right][0]]


def edit_body(body, pairs, chart, phase, original):
    edited = body.copy()
    for left, right in pairs:
        edited[left], edited[right] = edited[right], edited[left]
    affected_edges = {edge for pair in pairs for cell in pair for edge in (cell - 1, cell)
                      if 0 <= edge < len(body) - 1}
    if any(edited[edge] == edited[edge + 1] for edge in affected_edges):
        return None
    changed = original.copy()
    affected = {(cell - phase) // 3 for pair in pairs for cell in pair
                if 0 <= (cell - phase) // 3 < len(original)}
    for index in affected:
        start = phase + 3 * index
        profile = shape(tuple(chart[glyph] for glyph in edited[start:start + 3]))
        before_kind = 2 if original[index][0] is not None else original[index][2]
        after_kind = 2 if profile[0] is not None else profile[2]
        if after_kind != before_kind:
            return None
        changed[index] = profile
    return edited, broken(changed)


def rotation_menus(body, chart, phase, original, rng):
    first_donor = phase + 3 * s.WINDOW_TRIPLETS
    donors = [[pos for pos in range(first_donor, len(body)) if chart[body[pos]] == cls]
              for cls in range(3)]
    for pool in donors:
        rng.shuffle(pool)
    options = [(pair_id, phase + 3 * endpoint, cycle)
               for pair_id, pair in enumerate(s.PAIRS) for endpoint in pair for cycle in (1, 2)
               if phase + 3 * endpoint >= PROTECT]
    rng.shuffle(options)
    witnesses, checked = {}, 0
    for target, start, cycle in options:
        if target in witnesses:
            continue
        endpoint = range(start, start + 3)
        desired = [donors[(chart[body[cell]] + cycle) % 3] for cell in endpoint]
        for matched in itertools.product(*desired):
            if len(set(matched)) != 3:
                continue
            checked += 1
            pairs = list(zip(endpoint, matched))
            edit = edit_body(body, pairs, chart, phase, original)
            if edit is not None and edit[1] == [target]:
                witnesses[target] = (edit[0], pairs, cycle)
                break
    return witnesses, checked


def rivals(body, chart, phase, swap_rng, rotation_rng):
    original = roles(body, chart, phase)
    endpoint_cells = [(idx, pos) for idx in sorted(s.ENDPOINTS)
                      for pos in range(phase + 3 * idx, phase + 3 * idx + 3) if pos >= PROTECT]
    swaps = {i: [] for i in range(len(s.PAIRS))}
    swap_checks = 0
    for (a, left), (b, right) in itertools.combinations(endpoint_cells, 2):
        if a == b or chart[body[left]] == chart[body[right]]:
            continue
        swap_checks += 1
        candidate = edit_body(body, [(left, right)], chart, phase, original)
        if candidate is not None and len(candidate[1]) == 1:
            swaps[candidate[1][0]].append((left, right))
    rotations, rotation_checks = rotation_menus(body, chart, phase, original, rotation_rng)
    eligible = sorted(i for i in rotations if swaps[i])
    if not eligible:
        return None
    target = swap_rng.choice(eligible)
    left, right = swap_rng.choice(swaps[target])
    swapped, _ = edit_body(body, [(left, right)], chart, phase, original)
    rotated, donors, cycle = rotations[target]
    record = {"target": target, "swap": [left, right], "rotation": donors, "cycle": cycle,
              "swap_support": [len(swaps[i]) for i in range(len(s.PAIRS))],
              "rotation_support": sorted(rotations), "common_support": eligible,
              "swap_candidates_checked": swap_checks, "rotation_candidates_checked": rotation_checks}
    return swapped, rotated, record


def packet(case, cohort="main"):
    for attempt in range(64):
        seeds = seed_set(case, attempt, cohort)
        source = ScheduledSource(seeds, exponent=0)
        built = source.construct()
        rows = [list(body.labels) for body in built]
        swap_rng, rotation_rng = Random(seeds[3]), Random(seeds[4])
        edits = [rivals(body, source.chart, source.phase, swap_rng, rotation_rng) for body in rows[6:]]
        if all(edit is not None for edit in edits):
            swaps, rotations, records = zip(*edits)
            task = {"training": rows[:6], "arms": {"plant": rows[6:], "swap": swaps,
                                                   "rotation": rotations}}
            truth = {"chart": source.chart, "phase": source.phase, "attempt": attempt,
                     "edits": records, "seeds": seeds}
            return task, truth
    return None, {"unavailable": True, "attempts": 64}


def main():
    start, wall = s.utc(), perf_counter()
    protocol = s.GENERATED / "protocol.md"
    with protocol.open("xb") as stream:
        stream.write(s.NOTE.read_bytes())
    sources = s.source_manifest()
    s.save(s.RESULTS / "freeze.json", {"utc": s.utc(), "protocol": s.record(protocol), "sources": sources})
    tasks, answers = {}, {}
    for case in range(s.CASES):
        key = f"{case:02d}"
        tasks[key], answers[key] = packet(case)
    files = {"tasks": tasks, "answers": answers}
    for name, value in files.items():
        s.save(s.GENERATED / f"{name}.json", value)
    s.save(s.RESULTS / "inputs.json", {"start": start, "sealed": s.utc(),
           "wall_seconds": perf_counter() - wall, "protocol": s.record(protocol), "sources": sources,
           "files": {name: s.record(s.GENERATED / f"{name}.json") for name in files}})
    print(f"Generated {sum(value is not None for value in tasks.values())}/{s.CASES} matched packets")


if __name__ == "__main__":
    main()
