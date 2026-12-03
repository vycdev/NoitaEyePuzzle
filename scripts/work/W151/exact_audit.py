"""Enumerate the conditional sampler's physical offset probabilities."""

from collections import Counter
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, permutations, product
from math import log, sqrt
from pathlib import Path
import random
from time import perf_counter

from primary import BULK, NOTE, OUT, context, digest, load_donor, rows, utc, write
from source import Registration, Site, SourcePair, occurrences
from phase import SPLIT, non_double, positions
from experiment import BodyNull, Donor, donor_closure
from audit import literal_closure


DRAWS = 8192
PREFIX = "W151|exact|"


def legal_assignments(fixed, free, values, split):
    """Count assignments of two fixed multisets to coordinates of a path."""
    free_set = set(free)
    available = tuple(Counter(group) for group in values)
    boundary = {fixed[s] for t in free for s in (t - 1, t + 1)
                if 0 <= s < len(fixed) and s not in free_set}
    important = (set(available[0]) & set(available[1])) | boundary
    important.update(g for multiset in available for g, count in multiset.items() if count > 1)
    labels = sorted(important & (available[0].keys() | available[1].keys()))
    neutral = len(labels)
    totals = tuple(tuple(multiset[g] for g in labels) +
                   (sum(count for g, count in multiset.items() if g not in important),)
                   for multiset in available)
    rules = []
    for t in free:
        forced = {fixed[s] for s in (t - 1, t + 1)
                  if 0 <= s < len(fixed) and s not in free_set}
        allowed = tuple(k for k, glyph in enumerate(labels) if glyph not in forced) + (neutral,)
        rules.append((int(t >= split), t - 1 in free_set, allowed))

    @lru_cache(maxsize=None)
    def traverse(index, earlier, later, previous):
        if index == len(free):
            return 1
        group, adjacent, allowed = rules[index]
        counts = later if group else earlier
        total = 0
        for k in allowed:
            count = counts[k]
            if count == 0 or adjacent and k == previous and k != neutral:
                continue
            remaining = counts[:k] + (count - 1,) + counts[k + 1:]
            ways = traverse(index + 1, earlier if group else remaining, remaining if group else later, k)
            total += ways * (count if k == neutral else 1)
        return total

    if any(t + 1 not in free_set and fixed[t] == fixed[t + 1]
           for t in range(len(fixed) - 1) if t not in free_set):
        return 0
    return traverse(0, *totals, neutral)


def toy_check():
    rng = random.Random(PREFIX + "tiny")
    for _ in range(96):
        fixed = [rng.randrange(6) for _ in range(8)]
        free = sorted(rng.sample(range(8), rng.randint(2, 8)))
        groups = [tuple(rng.randrange(6) for t in free if (t >= 4) == late) for late in (False, True)]
        count = 0
        for lo, hi in product(*(set(permutations(values)) for values in groups)):
            candidate = list(fixed)
            for t, glyph in zip(free, lo + hi):
                candidate[t] = glyph
            count += all(a != b for a, b in zip(candidate, candidate[1:]))
        assert legal_assignments(fixed, free, groups, 4) == count


def literal_offset_options(donor, rounded, cells, prior):
    reg = donor.registration
    native = abs(reg.raw_offset)
    lower, upper = next((lo, hi) for lo, hi in ((1, 33), (34, 67), (68, 101)) if lo <= native <= hi)
    result = Counter()
    for separation in range(lower, upper + 1):
        for sign in (-1, 1):
            delta = sign * separation
            weight = prior.get((reg.length, separation), 0)
            if not weight:
                continue
            actual = min(range(-119, 120, 17), key=lambda x: (abs(delta - x), x)) if rounded else delta
            t = reg.anchor.start + actual
            entire = range(t, t + reg.length)
            if not all(x in cells[reg.body] for x in entire):
                continue
            if (t >= SPLIT) != (reg.receiving_start >= SPLIT) or t < SPLIT < t + reg.length:
                continue
            result[t] += weight
    return result


def exact_body(body, original, cells, donors, rounded, prior, implementation_options):
    moving = [d for d in donors if d.registration.body == body]
    targets = [literal_offset_options(d, rounded, cells, prior) for d in moving]
    expected_weights = {}
    counts = {}
    proposals = list(product(*(list(x.items()) for x in targets)))
    if len(proposals) <= 1:
        return None
    sampler = BodyNull(body, original[body], cells[body], donors, implementation_options)
    current_donor_cells = {t for d in donors for s in d.sites if s.body == body
                           for t in range(s.start, s.start + len(d.glyphs))}
    blank = tuple(t for t in cells[body] if t not in current_donor_cells)
    original_values = tuple(tuple(original[body][t] for t in blank if (t >= SPLIT) == late)
                            for late in (False, True))
    for proposal in proposals:
        coordinates = tuple(t for t, _ in proposal)
        weight = 1
        placements = [(d.registration.anchor.start, d.glyphs)
                      for d in donors if d.registration.anchor.body == body]
        for (t, multiplicity), d in zip(proposal, moving):
            placements.append((t, d.glyphs))
            weight *= multiplicity
        spans = [set(range(t, t + len(glyphs))) for t, glyphs in placements]
        blocked = set().union(*spans)
        if any(a.intersection(b | {min(b) - 1, max(b) + 1}) for a, b in combinations(spans, 2)):
            counts[coordinates] = 0
            expected_weights[coordinates] = 0
            continue
        fixed = list(original[body])
        for t, glyphs in placements:
            fixed[t:t + len(glyphs)] = glyphs
        free = tuple(t for t in cells[body] if t not in blocked)
        assert tuple(sum((t >= SPLIT) == late for t in free) for late in (False, True)) == tuple(map(len, original_values))
        counts[coordinates] = legal_assignments(fixed, free, original_values, SPLIT)
        expected_weights[coordinates] = weight * counts[coordinates]
    normalization = sum(expected_weights.values())
    assert normalization > 0
    exact = {offsets: Fraction(n, normalization) for offsets, n in expected_weights.items()}
    return sampler, exact, counts


def transitive_provenance():
    count = 0
    fingerprint = sha256()
    for parent in occurrences(16, 50):
        if len(parent.words) < 4:
            continue
        group = []
        for i in range(3):
            offset = sum(map(len, parent.words[:i]))
            words = parent.words[i:i + 2]
            pair = SourcePair(words, parent.runo, tuple(start + offset for start in parent.starts))
            length = len(pair.donor)
            if not 4 <= length <= 16:
                break
            reg = Registration(length, Site(2 * i, 25), 2 * i + 1, 17, 42)
            group.append(Donor(reg, pair, tuple(range(length))))
        if len(group) < 3 or len({d.source.donor for d in group}) < 3:
            continue
        positive = donor_closure(group)
        disjoint = donor_closure((group[0], group[2]))
        assert positive == dict(literal_closure(group)) and set(positive.values()) == {0}
        assert disjoint == dict(literal_closure((group[0], group[2]))) and set(disjoint.values()) == {0, 1}
        fingerprint.update(repr((parent.runo, parent.starts, parent.words)).encode())
        count += 1
        if count == 128:
            break
    return count, fingerprint.hexdigest()


def run():
    begin, clock = utc(), perf_counter()
    toy_check()
    prior, _, _, runs, _, conditions = context()
    cells = positions(runs)
    truth = {r["case"]: r for r in rows(BULK / "primary_truth.jsonl") if r["arm"] == "copy_only"}
    packets = {r["case"]: r["packet"] for r in rows(BULK / "primary_packets.jsonl") if r["case"] in truth}
    registry = {r["case"]: r for r in rows(BULK / "primary_oracle.jsonl") if r["case"] in truth}
    bodies = []
    size = 0
    for case, record in registry.items():
        donors = tuple(load_donor(d) for d in record["donors"])
        rounded = record["rounded"]
        options = [conditions[role, rounded][d.registration.condition] for role, d in zip(("cross", "local"), donors)]
        for body in sorted({d.registration.body for d in donors}):
            test = exact_body(body, packets[case], cells, donors, rounded, prior, options)
            if test is None:
                continue
            sampler, exact, counts = test
            size += len(exact)
            bodies.append((case, truth[case]["key"], body, sampler, exact, counts))
    assert bodies and size
    radius = sqrt(log(200 * size) / (2 * DRAWS))
    report = []
    for case, index, body, sampler, exact, counts in bodies:
        if perf_counter() - clock >= 600:
            raise TimeoutError("Exact offset auditing time cap")
        rng = random.Random(f"{PREFIX}{case}|{body}")
        observed = Counter()
        for _ in range(DRAWS):
            _, placements = sampler.draw(rng)
            observed[tuple(r.receiving_start for _, r in placements)] += 1
        assert observed.keys() <= exact.keys()
        distance = {d: abs(Fraction(observed[d], DRAWS) - p) for d, p in exact.items()}
        assert max(distance.values()) <= radius and all(p or not observed[d] for d, p in exact.items())
        report.append({"case": case, "key": index, "body": body, "attempts": sampler.attempts,
                       "cells": [[d, counts[d], [p.numerator, p.denominator], observed[d], float(distance[d])]
                                 for d, p in exact.items()]})
    transitive, replay_hash = transitive_provenance()
    assert transitive
    protocol = NOTE.read_text().split("### Follow-up C", 1)[1].split("### Follow-up D", 1)[0].split("## Results", 1)[0]
    write(OUT / "exact_audit.json", {
        "start_utc": begin, "end_utc": utc(), "elapsed_seconds": perf_counter() - clock,
        "script_sha256": digest(Path(__file__)), "protocol_sha256": sha256(protocol.encode()).hexdigest(),
        "tiny_fixture_counts": 96, "body_cases": len(bodies), "probability_cells": size,
        "draws_per_body": DRAWS, "hoeffding_radius": radius,
        "transitive_real_triples": transitive, "transitive_sha256": replay_hash, "report": report,
    })
    print(len(bodies), size, transitive, radius, max(c[-1] for r in report for c in r["cells"]))


if __name__ == "__main__":
    run()
