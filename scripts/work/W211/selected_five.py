"""Rank and independently replay 128 five-label subsets per selected cycle."""

import heapq
from itertools import combinations
from math import comb
import random
import resource
import time

from projection import LENGTHS, MENU, SEED, digest, finish, guard, library, load, timed_sets
from five import FiveOrbit, exact_by_permutations, literal_five
from placement import BitOrbit, LiteralOrbit

WIDTH = 128
CAP = 600


def primary_ranking(series, length, ceiling, width, deadline, lib):
    labels = range(length)
    minima = {}
    with BitOrbit(series, length, lib) as native:
        for i, four in enumerate(combinations(labels, 4)):
            if i % 512 == 0:
                guard(deadline, "quartet minima CPU cap")
            low = max(native.triple_min(part) for part in combinations(four, 3))
            high = ceiling
            while low < high:
                probe = (low + high) // 2
                if native.fits(four, probe) is None:
                    low = probe + 1
                else:
                    high = probe
            minima[four] = low

    def scores():
        for i, five in enumerate(combinations(labels, 5)):
            if i % 512 == 0:
                guard(deadline, "five-label ranking CPU cap")
            yield -max(minima[four] for four in combinations(five, 4)), five

    return heapq.nsmallest(width, scores()), minima


def replay_ranking(literal, width, ceiling, selected, deadline):
    boundary = -selected[-1][0]
    scores = {}
    labels = set(range(literal.length))
    for i, four in enumerate(combinations(range(literal.length), 4)):
        if i % 128 == 0:
            guard(deadline, "literal rank reconstruction CPU cap")
        if literal.exhaust(four, boundary - 1) is not None:
            continue
        score = boundary
        while literal.exhaust(four, score) is None:
            if score >= ceiling:
                raise ValueError("Selected quartet membership failed at its ceiling")
            score += 1
        for extra in labels.difference(four):
            trial = tuple(sorted((*four, extra)))
            scores[trial] = max(score, scores.get(trial, 0))
    actual = heapq.nsmallest(width, ((-value, subset) for subset, value in scores.items()))
    if actual != selected:
        raise ValueError("Literal ranking changed the selected prefix")
    return boundary, len(scores)


def qualify(lib, deadline):
    rng = random.Random(SEED + 1)
    results = []
    for length in (7, 8):
        series = [set(rng.sample(range(3 * length), 4)) for _ in range(length)]
        literal = LiteralOrbit(series, length)
        selected, minima = primary_ranking(series, length, length, 8, deadline, lib)
        exact = {four: exact_by_permutations(literal, four)
                 for four in combinations(range(length), 4)}
        all_five = sorted((-max(exact[four] for four in combinations(five, 4)), five)
                          for five in combinations(range(length), 5))
        if minima != exact or selected != all_five[:8]:
            raise ValueError("Ranking differs from the direct tiny permutation oracle")
        boundary, ties = replay_ranking(literal, 8, length, selected, deadline)
        results.append({"length": length, "quartets": len(exact), "quintuples": len(all_five),
                        "boundary": boundary, "scored_at_least_boundary": ties})
    return results


def probe_group(members, length, ceiling, times, deadline, lib, result):
    if members != sorted(set(members)) or len(members) != length:
        raise ValueError("Five-label ranking requires canonical numeric label order")
    series = [times[x] for x in members]
    literal = LiteralOrbit(series, length)
    native = FiveOrbit(series, length)
    selected, minima = primary_ranking(series, length, ceiling, WIDTH, deadline, lib)
    boundary, ties = replay_ranking(literal, WIDTH, ceiling, selected, deadline)
    result.update(ranking_boundary=boundary, scored_at_least_boundary=ties,
                  ranked_quartets=len(minima), selected=[
                      {"labels": [members[i] for i in subset], "score": -score}
                      for score, subset in selected
                  ])
    for score, subset in selected:
        guard(deadline, "five-label threshold CPU cap")
        leading = next(four for four in combinations(subset, 4) if minima[four] == -score)
        positive = native.fits(subset, ceiling, deadline, leading)
        if positive is None:
            if literal_five(literal, subset, ceiling, deadline) is not None:
                raise ValueError("Literal replay found a missing five-label placement")
            used = None
        else:
            used = literal.measure(subset, positive)
            if used > ceiling:
                raise ValueError("Five-label origins exceeded capacity")
        guard(deadline, "five-label replay CPU cap")
        result["decisions"].append({"origins": positive, "union": used})
    result["status"] = "COMPLETE"


def main():
    start, wall = time.process_time(), time.monotonic()
    prior = load("prepare")["five_cpu_seconds"]
    hard_cap = int(CAP - prior)
    resource.setrlimit(resource.RLIMIT_CPU, (hard_cap, hard_cap))
    audit = load("audit")
    survivors = [row for row in audit["replays"] if row["status"] == "FEASIBLE_QUARTET_PROJECTION"]
    lib = library()
    first_deadline = start + 350 - prior
    qualification = qualify(lib, first_deadline)
    if not survivors:
        finish("five", {"status": "SKIPPED_NO_SURVIVOR", "qualifications": qualification,
                        "groups": []}, start, wall)
        return
    index = survivors[0]["split"]
    first = load(f"split_{index}")
    times = timed_sets()
    deadline = start + CAP - prior - 8
    result = {"selected_split": index, "ceilings": [10, *MENU[index]],
              "witness_sha256": digest(first["witness"]),
              "qualifications": qualification, "groups": []}
    for group, (members, length, ceiling) in enumerate(zip(first["witness"], LENGTHS, MENU[index], strict=True)):
        begin = time.process_time()
        cutoff = first_deadline if group == 0 else min(deadline, begin + 250)
        receipt = {"length": length, "ceiling": ceiling, "status": "UNKNOWN",
                   "full_menu": comb(length, 5), "decisions": []}
        result["groups"].append(receipt)
        try:
            probe_group(members, length, ceiling, times, cutoff, lib, receipt)
        except TimeoutError as error:
            receipt["reason"] = str(error)
        receipt["cpu_seconds"] = time.process_time() - begin
        receipt["checked"] = len(receipt["decisions"])
        receipt["failed"] = sum(row["origins"] is None for row in receipt["decisions"])
    result["status"] = "COMPLETE" if all(row["status"] == "COMPLETE" for row in result["groups"]) else "UNKNOWN"
    finish("five", result, start, wall)


if __name__ == "__main__":
    main()
