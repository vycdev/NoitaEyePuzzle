"""Exhaust at most two alignment slips in the W299 first lines."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product
import json
from random import Random
from time import perf_counter

import replay
import screen

MOD = 83
H = 21
LIMIT = 2
SEED = 2990108
POLICIES = ("physical", "printed")


@lru_cache(maxsize=None)
def masks():
    alternatives = []
    for deleted in range(LIMIT + 1):
        for omissions in combinations(range(H), deleted):
            kept = tuple(i for i in range(H) if i not in omissions)
            for skipped in range(LIMIT - deleted + 1):
                for gaps in combinations_with_replacement(range(len(kept) + 1), skipped):
                    used = tuple(i + sum(gap <= i for gap in gaps) for i in range(len(kept)))
                    alternatives.append((kept, used, len(kept) + skipped))
    assert len(alternatives) == len(set(alternatives))
    return tuple(alternatives)


def correction(glyph, start, physical, printed, arm, policy):
    clock = physical if policy == "physical" else printed
    return (glyph - arm * (start + clock)) % MOD


def head_projection(head, observed, start, arm, policy, alignment):
    kept, used, _ = alignment
    text = "".join(head[i] for i in kept)
    cells = tuple(correction(observed[j], start, j, i, arm, policy) for i, j in zip(kept, used))
    return text, cells


def literal_hold(held, observed, start, arm, policy, end):
    return tuple(correction(observed[j], start, j, i, arm, policy)
                 for i, j in enumerate(range(end, end + len(held)), H))


def compatible(text, corrected):
    chart, _, _, conflict = screen.bind(text, corrected)
    return chart is not None and conflict is None


def masks_solver(head, held, observed, start, arm, policy):
    passed = set()
    complete = set()
    for alignment in masks():
        end = alignment[-1]
        if end + len(held) > len(observed):
            continue
        text, head_cells = head_projection(head, observed, start, arm, policy, alignment)
        if not compatible(text, head_cells):
            continue
        passed.add(alignment)
        held_cells = literal_hold(held, observed, start, arm, policy, end)
        if compatible(text + held, head_cells + held_cells):
            complete.add(alignment)
    return passed, complete


def path_solver(head, held, observed, start, arm, policy):
    paths, fits = set(), set()
    forward, reverse = {}, {}
    kept, physical = [], []

    def visit(i, j, used):
        if j + len(held) > len(observed):
            return
        if i == H:
            path = (tuple(kept), tuple(physical), j)
            paths.add(path)
            drawn = [correction(observed[q], start, q, k, arm, policy) for k, q in zip(kept, physical)]
            drawn.extend(literal_hold(held, observed, start, arm, policy, j))
            letters = "".join(head[k] for k in kept) + held
            if replay.kernel(letters) == replay.kernel(tuple(drawn)):
                fits.add(path)
            if used < LIMIT:
                visit(i, j + 1, used + 1)
            return
        if used < LIMIT:
            visit(i + 1, j, used + 1)
            visit(i, j + 1, used + 1)
        if j == len(observed):
            return
        letter = head[i]
        rank = correction(observed[j], start, j, i, arm, policy)
        if (letter in forward and forward[letter] != rank) or (rank in reverse and reverse[rank] != letter):
            return
        new = letter not in forward
        forward[letter], reverse[rank] = rank, letter
        kept.append(i)
        physical.append(j)
        visit(i + 1, j + 1, used)
        kept.pop()
        physical.pop()
        if new:
            del forward[letter]
            del reverse[rank]

    visit(0, 0, 0)
    return paths, fits


def cost(certificate):
    kept, used, end = certificate
    return H - len(kept) + end - len(used)


def probe(head, held, observed, start, arm, policy, frames, counts):
    basis = masks_solver(head, held, observed, start, arm, policy)
    replayed = path_solver(head, held, observed, start, arm, policy)
    assert basis == replayed, (start, arm, policy, head)
    for path in basis[0]:
        kept, used, end = path
        coordinates = tuple(replay.read_observed(frames[start + j + 1]) for j in used)
        assert coordinates == tuple(observed[j] for j in used)
        counts["restored_head_physical_cells"] += len(coordinates)
        if path not in basis[1]:
            continue
        given, ranks = head_projection(head, observed, start, arm, policy, path)
        full = given + held
        codes = ranks + literal_hold(held, observed, start, arm, policy, end)
        chart = dict(zip(full, codes))
        inverse = {g: c for c, g in chart.items()}
        assert len(chart) == len(inverse)
        timeline = tuple(zip(kept, used)) + tuple((i, j) for i, j in enumerate(range(end, end + len(held)), H))
        read = []
        for i, j in timeline:
            seen = correction(replay.read_observed(frames[start + j + 1]), start, j, i, arm, policy)
            read.append(inverse[seen])
        assert "".join(read) == full
        counts["restored_complete_physical_cells"] += len(read)
    return basis


def synthesize(head, held, certificate, start, arm, policy, rng):
    word = head + held
    kept, used, end = certificate
    labels = sorted(set(word))
    chart = dict(zip(labels, rng.sample(range(MOD), len(labels))))
    observed = [rng.randrange(MOD) for _ in range(end + len(held))]
    for i, j in tuple(zip(kept, used)) + tuple(enumerate(range(end, end + len(held)), H)):
        t = i if policy == "printed" else j
        observed[j] = (chart[word[i]] + arm * (start + t)) % MOD
    return observed


def controls():
    rng = Random(SEED)
    banks = defaultdict(list)
    for path in masks():
        kept, used, end = path
        banks[end - len(used), H - len(kept)].append(path)
    planned = ((1, 0), (0, 1), (2, 0), (1, 1))
    counts = Counter()
    records = []
    for spelling, arm, policy, repeat in product(screen.SPELLINGS, (0, 1), POLICIES, range(4)):
        v = "AB"[repeat % 2]
        head, held = screen.HEADS[spelling][v], screen.HOLDS[v]
        chosen = rng.choice(banks[planned[repeat]])
        start = rng.randrange(24, 80)
        observed = synthesize(head, held, chosen, start, arm, policy, rng)
        frame = replay.reverse_build({"T": [0] * start + observed})["T"]
        found = probe(head, held, observed, start, arm, policy, frame, counts)
        assert chosen in found[1]
        records.append((spelling, arm, policy, v, chosen, len(found[0]), len(found[1])))
    return {"seed": SEED, "records": records, "replayed": counts}


def eye_scan():
    atlas, bodies, frames = replay.physical.load_frames()
    memo = {}
    count = Counter()
    assignments = Counter()
    case_details = []
    for row, offset, spelling, arm, policy, order in product(atlas, (0, 4), screen.SPELLINGS, (0, 1), POLICIES, screen.ORDERS):
        legs = []
        for (panel, t, _), v in zip(atlas[row], order):
            start = t + offset
            head, held = screen.HEADS[spelling][v], screen.HOLDS[v]
            observed = bodies[panel][start:start + H + LIMIT + len(held)]
            if H - LIMIT + len(held) > len(observed):
                break
            key = (panel, start, spelling, v, arm, policy)
            if key not in memo:
                restored, exact = probe(head, held, observed, start, arm, policy, frames[panel], count)
                memo[key] = (Counter(map(cost, restored)), Counter(map(cost, exact)))
            legs.append(memo[key])
        if len(legs) != 2:
            continue
        prefix = ("mixed" if order in screen.MIXED else "same", arm, policy)
        assignments[prefix + ("eligible",)] += 1
        for label, mode in (("head", 0), ("full", 1)):
            if all(leg[mode] for leg in legs):
                min_sum = sum(min(leg[mode]) for leg in legs)
                assignments[prefix + (f"{label}_restored",)] += 1
                case_details.append((row, offset, spelling, arm, policy, order, label, min_sum))
    return {"unique_leg_probes": len(memo), "assignments": [[*k, n] for k, n in sorted(assignments.items())],
            "certificate_counts": [[*k, head, full] for k, (head, full) in sorted(memo.items()) if head],
            "restored_assignments": case_details, "replayed": count}


def main():
    started = perf_counter()
    synthetic = controls()
    target = eye_scan()
    receipt = {"masks_per_in_bounds_leg_maximum": len(masks()), "controls": synthetic, "eyes": target,
               "wall_seconds": perf_counter() - started}
    (replay.OUT / "alignment_slips.json").write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n")
    print({"masks": len(masks()), "eye_unique_leg_probes": target["unique_leg_probes"],
           "eye_assignments": target["assignments"], "eye_checks": target["replayed"], "seconds": receipt["wall_seconds"]})


if __name__ == "__main__":
    main()
