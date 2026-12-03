"""Synthetic placement controls for a three-seam rooted-quartet menu."""

import json
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

from quartet_screen import (PATTERNS, QUARTETS, TreeBank, digest, evaluate, label_site, protocol_digest,
                            rotated, save, split_id, utc, valid_shifts)
from replay import Reference, incidences, legal_rotations
from root_census import fraction_value


MENU = (25, 51, 77)
TRUE_CUTS = (38, 47, 50, 51, 52, 55, 64)
RATES = (Fraction(1), Fraction(1, 4))
SIZE = 64
NULL_SIZE = 8
REPLICATES = 199
SEED = 9002136
NULL_SEED = 9002137


def distinct_site(rng, previous):
    while True:
        candidate = rng.sample(range(83), 6)
        if all(a != b for a, b in zip(candidate, previous)):
            return candidate


def planted(rng, bank, links, truth, rate):
    left = rng.randrange(len(bank.trees))
    right = rng.choice(links[left])
    signatures = bank.signatures[left], bank.signatures[right]
    rows = []
    previous = [None] * 6
    for clock in range(120):
        if rng.random() < rate:
            split = rng.choice(signatures[int(clock >= truth)])
            previous = label_site(rng, split, previous)
        else:
            previous = distinct_site(rng, previous)
        rows.append(previous)
    return tuple(zip(*rows)), signatures, [bank.names[i] for i in (left, right)]


def collect(bodies):
    """Use direct pair comparisons and keep one incidence list across all cuts."""
    result = defaultdict(list)
    for clock, row in enumerate(zip(*bodies)):
        if len(set(row)) > 4:
            continue
        for quad in QUARTETS:
            values = tuple(row[i] for i in quad)
            for pattern in PATTERNS:
                a, b, c, d = (values[i] for i in pattern)
                if a == b and c == d and a != c:
                    result[split_id(quad, pattern)].append(clock)
                    break
    return dict(result)


def share(events, cut):
    sides = {}, {}
    for split, clocks in events.items():
        earlier = [t for t in clocks if t < cut]
        later = [t for t in clocks if t >= cut]
        if earlier:
            sides[0][split] = earlier
        if later:
            sides[1][split] = later
    return list(sides)


def reference_score(ref, events, cut):
    l = {split for split, clocks in events.items() if min(clocks) < cut}
    r = {split for split, clocks in events.items() if max(clocks) >= cut}
    if min(len(l), len(r)) < 4:
        return 0
    a, b = ref.candidates(l), ref.candidates(r)
    if not a.isdisjoint(b):
        return 0
    return min(len(l), len(r)) if any(ref.moves[name].keys() & b for name in a) else 0


def rotation_tails(bank, ref, bodies, observed, rng, independent_rng):
    legal = [valid_shifts(body) for body in bodies]
    reference = [legal_rotations(body) for body in bodies]
    assert legal == [list(row) for row in reference]
    maxima = []
    for _ in range(REPLICATES):
        shifts = [rng.choice(row) for row in legal]
        replayed_shifts = [independent_rng.choice(list(row)) for row in reference]
        assert shifts == replayed_shifts
        packet = tuple(rotated(body, shift) for body, shift in zip(bodies, shifts))
        replayed = tuple(row[shift] for row, shift in zip(reference, replayed_shifts))
        assert packet == replayed
        events = collect(packet)
        independent_events = incidences(replayed, (0,) * 6)[1]
        assert events == independent_events
        scores = [evaluate(bank, share(events, cut))["score"] for cut in MENU]
        assert scores == [reference_score(ref, independent_events, cut) for cut in MENU]
        maxima.append(max(scores))
    return 1 + sum(score >= observed for score in maxima), dict(Counter(maxima))


def phase_tail(bank, reference, events, independent, observed):
    scores = [max(evaluate(bank, share(events, cut + phase))["score"] for cut in MENU)
              for phase in range(-24, 25)]
    assert scores == [max(reference_score(reference, independent, cut + phase) for cut in MENU)
                      for phase in range(-24, 25)]
    return sum(score >= observed for score in scores), scores


def trial(bank, ref, links, rng, rotation_rngs, true_cut, rate, replicate):
    bodies, signatures, trees = planted(rng, bank, links, true_cut, rate)
    assert ref.signatures[trees[0]] != ref.signatures[trees[1]]
    assert trees[1] in ref.moves[trees[0]]
    events = collect(bodies)
    independent = incidences(bodies, (0,) * 6)[1]
    assert events == independent
    rows = [evaluate(bank, share(events, cut)) for cut in MENU]
    for cut, row in zip(MENU, rows):
        ref.verify_decision(incidences(bodies, (cut,) * 6), row)
    best = max(row["score"] for row in rows)
    winners = [cut for cut, row in zip(MENU, rows) if best and row["score"] == best]
    s = len(set(signatures[0]) & set(signatures[1]))
    oracle = (1 - rate + rate * Fraction(s, 15)) ** abs(true_cut - 51)
    fit_mid = all(set(site) <= set(signature) for site, signature in zip(share(events, 51), signatures))
    independent_fit = all(split in signatures[int(t >= 51)]
                          for split, clocks in independent.items() for t in clocks)
    assert fit_mid == independent_fit
    detail = dict(replicate=replicate, trees=trees, scores=[row["score"] for row in rows], winners=winners,
                  shared_splits=s, supplied_topologies_fit_middle=fit_mid)
    if replicate >= NULL_SIZE:
        return detail, None, oracle
    rotation, maxima = rotation_tails(bank, ref, bodies, best, *rotation_rngs)
    phase, phases = phase_tail(bank, ref, events, independent, best)
    detail.update(rotation_tail=[rotation, REPLICATES + 1], rotation_max_histogram=maxima,
                  phase_tail=[phase, len(phases)], phase_maxima=phases,
                  unique_rotation_lead=len(winners) == 1 and rotation * 20 <= REPLICATES + 1,
                  unique_phase_lead=len(winners) == 1 and phase * 20 <= len(phases))
    example = None
    if true_cut not in MENU and detail["unique_rotation_lead"]:
        example = dict(real_cut=true_cut, density=str(rate), labels=list(zip(*bodies)),
                       positive_nominal_row=rows[MENU.index(winners[0])], **detail)
    return detail, example, oracle


def main():
    started = utc()
    clock = time.perf_counter()
    bank = TreeBank()
    ref = Reference()
    links = [sorted(j for j in adjacent if bank.signatures[i] != bank.signatures[j])
             for i, adjacent in enumerate(bank.moves)]
    rng = random.Random(SEED)
    rotations = random.Random(NULL_SEED), random.Random(NULL_SEED)
    table = []
    examples = []
    for rate in RATES:
        for cut in TRUE_CUTS:
            rows = []
            expected = Fraction()
            first = None
            for i in range(SIZE):
                row, witness, oracle = trial(bank, ref, links, rng, rotations, cut, rate, i)
                rows.append(row)
                expected += oracle
                if witness and first is None:
                    first = witness
            if first is not None:
                examples.append(first)
            summary = dict(true_cut=cut, rate=str(rate), packets=SIZE,
                           unique_winners=dict(Counter(row["winners"][0] for row in rows
                                                       if len(row["winners"]) == 1)),
                           ties=sum(len(row["winners"]) > 1 for row in rows),
                           no_calls=sum(not row["winners"] for row in rows),
                           oracle_fit_at_middle=sum(row["supplied_topologies_fit_middle"] for row in rows),
                           oracle_mean=fraction_value(expected / SIZE),
                           unique_rotation_leads=sum(row["unique_rotation_lead"] for row in rows[:NULL_SIZE]),
                           unique_phase_leads=sum(row["unique_phase_lead"] for row in rows[:NULL_SIZE]))
            table.append(dict(summary=summary, trials=rows[:NULL_SIZE]))
            print(json.dumps(summary), flush=True)
    payload = dict(started_utc=started, ended_utc=utc(), wall_seconds=time.perf_counter() - clock,
                   protocol_sha256=protocol_digest("Follow-up 4 — Distinguish a seam switch from an off-seam switch"),
                   script_sha256=digest(Path(__file__)), seed=SEED, null_seed=NULL_SEED,
                   nominal_menu=MENU, total_packets=len(table) * SIZE, null_screened_packets=len(table) * NULL_SIZE,
                   rotation_trials=len(table) * NULL_SIZE * REPLICATES,
                   phase_menus=len(table) * NULL_SIZE * 49, conditions=table, example_false_localizations=examples)
    save("seam_placement.json", payload)


if __name__ == "__main__":
    main()
