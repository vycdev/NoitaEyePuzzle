"""Paired synthetic tests of accidental quartet equalities."""

import json
import math
import random
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

from quartet_screen import (RESULT, TreeBank, digest, evaluate, label_site, protocol_digest, save,
                            utc)
from replay import Reference, incidences
from root_census import fraction_value
from seam_placement import collect, distinct_site, share


SIZE = 256
SEEDS = (9002138, 9002139, 9002140)
ALPHABET = 83
ARMS = ("one_move", "fixed", "distant")


def chance_site(rng, previous):
    row = []
    for label in previous:
        if label is None:
            row.append(rng.randrange(ALPHABET))
        else:
            rank = rng.randrange(ALPHABET - 1)
            row.append(rank + (rank >= label))
    return row


def plant_schedule(rng, bank, arm):
    left = rng.randrange(len(bank.trees))
    if arm == "one_move":
        right = rng.choice(sorted(bank.moves[left]))
    elif arm == "fixed":
        right = left
    else:
        right = rng.randrange(len(bank.trees))
        while right == left or right in bank.moves[left]:
            left, right = rng.randrange(len(bank.trees)), rng.randrange(len(bank.trees))
    planted = {}
    for clock in range(120):
        if rng.randrange(4) == 0:
            planted[clock] = rng.choice(bank.signatures[right if clock >= 60 else left])
    return left, right, planted


def packet(rng, planted, noise):
    previous = [None] * 6
    rows = []
    for clock in range(120):
        split = planted.get(clock)
        previous = label_site(rng, split, previous) if split else noise(rng, previous)
        rows.append(previous)
    result = tuple(zip(*rows))
    assert all(all(a != b for a, b in zip(body, body[1:])) for body in result)
    return result


def multiplicities(total, at_least=1):
    if not total:
        yield ()
    for next_count in range(at_least, total + 1):
        for suffix in multiplicities(total - next_count, next_count):
            yield (next_count,) + suffix


def set_partitions(elements):
    if not elements:
        yield ()
        return
    element, *remaining = elements
    for rest in set_partitions(remaining):
        yield ((element,),) + rest
        for index, group in enumerate(rest):
            yield rest[:index] + ((element,) + group,) + rest[index + 1:]


def split_multiplicity(profile):
    twos = [math.comb(n, 2) for n in profile]
    return sum(a * b for i, a in enumerate(twos) for b in twos[i + 1:])


def glyph_collisions():
    actual = Counter()
    for profile in multiplicities(6):
        divisor = math.prod(math.factorial(n) for n in profile) * math.prod(
            math.factorial(n) for n in Counter(profile).values())
        assert math.factorial(6) % divisor == 0
        arrangements = math.factorial(6) // divisor
        colors = math.prod(range(ALPHABET - len(profile) + 1, ALPHABET + 1))
        actual[split_multiplicity(profile)] += arrangements * colors
    alternative = Counter()
    for partition in set_partitions(list(range(6))):
        # Count actual four-position subgroups without relying on multiplicity profiles.
        symbols = {index: label for label, group in enumerate(partition) for index in group}
        actual_splits = 0
        for quartet in combinations(range(6), 4):
            counts = Counter(symbols[i] for i in quartet)
            actual_splits += sorted(counts.values()) == [2, 2]
        alternative[actual_splits] += math.prod(range(ALPHABET - len(partition) + 1, ALPHABET + 1))
    assert actual == alternative and sum(actual.values()) == ALPHABET ** 6
    denominator = ALPHABET ** 6
    return dict(probability_nonempty=fraction_value(1 - Fraction(actual[0], denominator)),
                expected_incidences=fraction_value(Fraction(sum(k * n for k, n in actual.items()), denominator)),
                exact_multiplicity_numerators=dict(sorted(actual.items())), denominator=denominator)


def ideal_small_control_pass():
    values = json.loads((RESULT / "root_census.json").read_text())["oracle"]
    tp = Fraction(values["dense_existential_true"]["exact"])
    fp = Fraction(values["dense_existential_distant"]["exact"])
    true_pass = sum(math.comb(8, n) * tp ** n * (1 - tp) ** (8 - n) for n in range(6, 9))
    false_pass = sum(math.comb(8, n) * fp ** n * (1 - fp) ** (8 - n) for n in range(2))
    assert true_pass == sum(tp ** sum(bits) * (1 - tp) ** (8 - sum(bits))
                            for bits in product(range(2), repeat=8) if sum(bits) >= 6)
    assert false_pass == sum(fp ** sum(bits) * (1 - fp) ** (8 - sum(bits))
                             for bits in product(range(2), repeat=8) if sum(bits) <= 1)
    return dict(one_move_pass=fraction_value(true_pass), distant_pass=fraction_value(false_pass),
                fixed_pass=fraction_value(Fraction(1)), combined_pass=fraction_value(true_pass * false_pass))


def trial(bank, ref, planted_rng, label_rngs, arm, n):
    left, right, planned = plant_schedule(planted_rng, bank, arm)
    a, b = bank.names[left], bank.names[right]
    assert (b in ref.moves[a], a == b) == (arm == "one_move", arm == "fixed")
    detail = dict(replicate=n, generating_trees=[a, b], informative_clocks=len(planned))
    for name, rng, noise in zip(("clean", "chance"), label_rngs, (distinct_site, chance_site)):
        bodies = packet(rng, planned, noise)
        events = collect(bodies)
        independent = incidences(bodies, (0,) * 6)[1]
        assert events == independent
        for split, clocks in events.items():
            assert all(t not in planned or planned[t] == split for t in clocks)
        assert all(t in events[split] for t, split in planned.items())
        extras = {split: [t for t in times if t not in planned] for split, times in events.items()}
        extras = {split: times for split, times in extras.items() if times}
        if name == "clean":
            assert not extras
        evidence = share(events, 60)
        output = evaluate(bank, evidence)
        ref.verify_decision(incidences(bodies, (60,) * 6), output)
        detail[name] = dict(flag=bool(output["score"]), adequate=output["adequate"],
                            incompatible_flanks=sum(n == 0 for n in output["supporting_trees"]),
                            extra_incidences=sum(map(len, extras.values())),
                            extra_clocks=len({t for values in extras.values() for t in values}),
                            extras=extras, output=output)
    return detail


def main():
    started = utc()
    clock = time.perf_counter()
    bank = TreeBank()
    ref = Reference()
    planner, clean_rng, chance_rng = map(random.Random, SEEDS)
    arms = {}
    for arm in ARMS:
        trials = [trial(bank, ref, planner, (clean_rng, chance_rng), arm, i) for i in range(SIZE)]
        paired = Counter((row["clean"]["flag"], row["chance"]["flag"]) for row in trials)
        keys = ("flag", "adequate", "incompatible_flanks", "extra_incidences", "extra_clocks")
        overview = {mode: {key: sum(row[mode][key] for row in trials) for key in keys}
                    for mode in ("clean", "chance")}
        arms[arm] = dict(
            pairs=SIZE, inactive_clocks=sum(120 - row["informative_clocks"] for row in trials),
            packets_with_extra_evidence=sum(bool(row["chance"]["extras"]) for row in trials),
            paired_flags={f"{int(a)}{int(b)}": n for (a, b), n in paired.items()},
            overview=overview,
            first_created=next((r for r in trials if not r["clean"]["flag"] and r["chance"]["flag"]), None),
            first_lost=next((r for r in trials if r["clean"]["flag"] and not r["chance"]["flag"]), None),
        )
    result = dict(started_utc=started, ended_utc=utc(), wall_seconds=time.perf_counter() - clock,
                  protocol_sha256=protocol_digest("Follow-up 5 — Stress the exact split rule with chance collisions"),
                  script_sha256=digest(Path(__file__)), seeds=SEEDS, arms=arms,
                  exact_iid_clock=glyph_collisions(), ideal_8_per_arm_gate=ideal_small_control_pass())
    save("chance_collisions.json", result)
    print(json.dumps({arm: {k: v for k, v in data.items() if not k.startswith("first_")}
                      for arm, data in arms.items()}, indent=2))


if __name__ == "__main__":
    main()
