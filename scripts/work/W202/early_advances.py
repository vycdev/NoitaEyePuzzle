"""Exhaustive constant-advance screen, with a pair-equation replay."""

from collections import Counter
from itertools import combinations
import json
from random import Random
from time import perf_counter

import replay
from screen import ALPHABET, HEAD, LENGTHS, MOD, PANELS, RESULTS, TAILS, bind, grade, read_eyes


STARTS = range(25)
POSITIONS = range(len(HEAD))
DELETIONS = tuple(skip for n in range(3) for skip in combinations(POSITIONS, n))
RETAINED = tuple(tuple(i for i in POSITIONS if i not in skip) for skip in DELETIONS)


def all_slopes(raw, start, ranks):
    head = raw[start : start + len(HEAD)]
    return tuple(
        step for step in range(MOD)
        if bind(HEAD, tuple((ranks[glyph] + step * (start + i)) % MOD for i, glyph in enumerate(head)),
                0, len(HEAD), {}, {}) is None
    )


def solve_from_pair(raw, start, ranks):
    head = tuple(ranks[glyph] for glyph in raw[start : start + len(HEAD)])
    left, right = next((i, j) for j in POSITIONS for i in range(j) if HEAD[i] == HEAD[j])
    step = (head[left] - head[right]) * pow(right - left, -1, MOD) % MOD
    ids = tuple((rank + step * i) % MOD for i, rank in enumerate(head))
    repeated_steps = {
        (head[i] - head[j]) * pow(j - i, -1, MOD) % MOD
        for j in POSITIONS for i in range(j) if HEAD[i] == HEAD[j]
    }
    if len(repeated_steps) > 1:
        return (), "incompatible_repeat_steps", step
    if not replay.pairwise_consistent(HEAD, ids):
        return (), "unequal_letter_collision", step
    return (step,), "compatible", step


def scan(body, alphabet, panel):
    ranks = {glyph: rank for rank, glyph in enumerate(alphabet)}
    reasons = Counter()
    witnesses = []
    for start in STARTS:
        slopes = all_slopes(body, start, ranks)
        analytical, reason, _ = solve_from_pair(body, start, ranks)
        assert slopes == analytical
        reasons[reason] += 1
        for step in slopes:
            rows = replay.clock_rows(alphabet, len(body), step)
            for issue, tail in enumerate(TAILS):
                result = grade(body, alphabet, ranks, (start, step, issue), HEAD, tail)
                replay.verify_row(HEAD + tail, len(HEAD), start, body, rows, result)
                witnesses.append({"panel": panel, "setting": (start, step, issue), "result": result})
    return witnesses, reasons


def signature(symbols):
    labels = {}
    return tuple(labels.setdefault(value, len(labels)) for value in symbols)


SOURCE_SIGNATURES = tuple(signature(HEAD[i] for i in kept) for kept in RETAINED)


def covers(edges, budget):
    if not edges:
        return True
    if budget == 0:
        return False
    return any(covers([edge for edge in edges if cell not in edge], budget - 1) for cell in edges[0])


def erasure_dose(ids):
    edges = [(i, j) for j in POSITIONS for i in range(j)
             if (HEAD[i] == HEAD[j]) != (ids[i] == ids[j])]
    cover = next((n for n in range(3) if covers(edges, n)), None)
    exhaustive = next((len(removed) for removed, kept, source in zip(DELETIONS, RETAINED, SOURCE_SIGNATURES)
                       if signature(ids[i] for i in kept) == source), None)
    assert cover == exhaustive
    return cover


def controls():
    controls = []
    for k in range(24):
        seed = 20261203402 + k
        rng = Random(seed)
        start, step, issue, panel = 7 * k % 25, (82 + 31 * k) % MOD, k % 2, k % 9
        chart = rng.sample(ALPHABET, 26)
        source = HEAD + TAILS[issue]
        ids = tuple(chart[ord(letter) - ord("A")] for letter in source)
        body = rng.choices(ALPHABET, k=LENGTHS[panel])
        body[start : start + len(source)] = ((slot - step * (start + i)) % MOD
                                            for i, slot in enumerate(ids))
        body = tuple(body)
        witnesses, _ = scan(body, ALPHABET, PANELS[panel])
        declared, = [row for row in witnesses if row["setting"] == (start, step, issue)]
        assert declared["result"]["stage"] == "compatible"
        physical = replay.clock_rows(ALPHABET, len(body), step)
        assert tuple(physical[start + i][slot] for i, slot in enumerate(ids)) == body[start : start + len(source)]

        edited = list(ids[:len(HEAD)])
        targets = [i for i in POSITIONS if HEAD.index(HEAD[i]) == i and HEAD.count(HEAD[i]) > 1]
        fresh = sorted(set(ALPHABET) - set(edited))
        for i, rank in zip(targets[:k % 4], fresh):
            edited[i] = rank
        dose = erasure_dose(edited)
        assert dose == (k % 4 if k % 4 < 3 else None)
        controls.append({"seed": seed, "setting": declared["setting"], "panel": PANELS[panel],
                         "expected_erasure_dose": k % 4, "rescued_dose": dose})
    return controls


def main():
    begin = perf_counter()
    synthetic = controls()
    eyes, alphabet = read_eyes()
    ranks = {glyph: rank for rank, glyph in enumerate(alphabet)}
    witnesses = []
    reasons = Counter()
    doses = Counter()
    erasure_witnesses = []
    anchors = []
    for panel, body in zip(PANELS, eyes):
        rows, rejected = scan(body, alphabet, panel)
        witnesses.extend(rows)
        reasons.update(rejected)
        for start in (0, 1):
            _, reason, step = solve_from_pair(body, start, ranks)
            anchors.append({"panel": panel, "start": start, "first_repeat_step": step, "status": reason})
            for step in range(MOD):
                ids = tuple((ranks[body[start + i]] + step * (start + i)) % MOD for i in POSITIONS)
                dose = erasure_dose(ids)
                doses[str(dose)] += 1
                if dose is not None:
                    erasure_witnesses.append((panel, start, step, dose))
    output = {"controls": synthetic, "head_status": dict(reasons), "eye_rows": witnesses,
              "erasure_doses": dict(doses), "erasure_witnesses": erasure_witnesses,
              "anchor_first_repeat_steps": anchors, "seconds": perf_counter() - begin}
    (RESULTS / "early_advances.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: output[key] for key in ("head_status", "erasure_doses", "seconds")}))
    print("qualified controls:", len(synthetic), "issue rows:", len(witnesses))


if __name__ == "__main__":
    main()
