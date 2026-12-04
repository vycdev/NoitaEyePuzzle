"""Exact joint W247 score using the laminar family of suffix partition events."""

import argparse
import json
from collections import Counter
from fractions import Fraction
from itertools import product
from random import Random
from time import perf_counter

import replay
from exact_support import count_suffix, denominator
from screen import OUT, PANELS, qualifies, repeats, signature, write_json


def longest_histogram(body_head, marginal, legal_count):
    """The longest-width atom at each node excludes its disjoint children."""
    positive = {w: count for w, count in sorted(marginal.items()) if count > 0}
    parent = {}
    for child in positive:
        parents = []
        for w in positive:
            if w >= child:
                break
            smaller, shared = body_head[:w], body_head[child - w:child]
            compatible = signature(smaller) == signature(shared)
            assert compatible == (replay.equality_set(smaller) == replay.equality_set(shared))
            if compatible:
                assert positive[child] <= positive[w]
                parents.append(w)
        parent[child] = max(parents, default=0)

    mass = {0: legal_count, **positive}
    for child, w in parent.items():
        mass[w] -= positive[child]
    assert min(mass.values()) >= 0 and sum(mass.values()) == legal_count
    return {w: count for w, count in mass.items() if count}, parent


def convolve(masses):
    joint = {(0, 0): Fraction(1)}
    for local in masses:
        updated = Counter()
        for (old_count, old_sum), mass in joint.items():
            for width, probability in local.items():
                updated[old_count + (width > 0), old_sum + width] += mass * probability
        joint = updated
    assert sum(joint.values()) == 1
    return joint


def enumeration_oracle():
    rng = Random(24705)
    results = Counter()
    for trial in range(120):
        alphabet = 3 + (trial % 2)
        n = 5 + trial % 3
        previous = rng.randrange(alphabet + 1)
        while True:
            original = tuple(rng.randrange(alphabet) for _ in range(n))
            if original[0] != previous and replay.no_double(original):
                break
        hist = Counter(original)
        support = [word for word in product(sorted(hist), repeat=n)
                   if word[0] != previous and replay.no_double(word) and Counter(word) == hist]
        if trial % 3:
            head = rng.choice(support)
        else:
            head = original
        widths = range(2, n + 1)
        rich_only = trial % 4 == 0
        marginal = {w: count_suffix(original, previous, head[:w])
                    for w in widths if not rich_only or qualifies(repeats(head[:w]))}
        exact, parents = longest_histogram(head, marginal, denominator(original, previous))
        hit_sets = {w: {word for word in support if replay.equality_set(word[-w:]) == replay.equality_set(head[:w])}
                    for w in marginal}
        literal = Counter(max((w for w in marginal if word in hit_sets[w]), default=0) for word in support)
        assert exact == literal
        for large in parents:
            for small in parents:
                if small >= large:
                    continue
                if replay.equality_set(head[large - small:large]) == replay.equality_set(head[:small]):
                    assert hit_sets[large] <= hit_sets[small]
                    results["nested_nonempty_pairs"] += 1
                else:
                    assert not hit_sets[large] & hit_sets[small]
                    results["disjoint_nonempty_pairs"] += 1
        results["cases"] += 1
        results["rich_only_cases"] += rich_only
        results["legal_block_strings"] += len(support)
        results["widest_atoms"] += len(exact)

    assert results["nested_nonempty_pairs"] > 0 and results["disjoint_nonempty_pairs"] > 0
    return results


def fraction_json(x):
    return [x.numerator, x.denominator]


def moving_obstruction(head, moves, terminal):
    fixed_counts = sorted(Counter(v for i, v in enumerate(head) if i not in moves).values(), reverse=True)
    capacity = sorted(Counter(terminal).values(), reverse=True)
    capacity += [0] * max(0, len(fixed_counts) - len(capacity))
    witness = next((i for i, (need, have) in enumerate(zip(fixed_counts, capacity)) if need > have), None)
    return dict(obstructed=witness is not None, multiplicity_rank=witness,
                fixed_head_multiplicities=fixed_counts, terminal_capacity=capacity)


def check_eye():
    assert json.loads((OUT / "exact_packet_oracle.json").read_text(encoding="utf-8"))["status"] == "passed"
    fixed = json.loads((OUT / "exact_eyes.json").read_text(encoding="utf-8"))
    eyes, _ = replay.physical()
    _, _, menus, plans = replay.atlas_geometry()
    details, certificates, packet_masses = {}, [], []
    for name, body, menu, spans in zip(PANELS, eyes, menus, plans):
        if not menu:
            packet_masses.append({0: Fraction(1)})
            continue
        start, stop = spans[-1]
        terminal = body[start:stop]
        moves = {at for a, b in spans for at in range(a, b)}
        panel = fixed["panels"][name]
        exact = {row["width"]: row["full_shape_numerator"] for row in panel["widths"]}
        assert list(exact) == menu
        for w in menu:
            if moves & set(range(w)):
                resolution = moving_obstruction(body[:w], moves, terminal)
                certificates.append(dict(panel=name, width=w, **resolution))
                if not resolution["obstructed"]:
                    return dict(status="unknown", certificates=certificates)
                assert exact[w] == 0
        den = denominator(terminal, body[start - 1])
        assert den == panel["exact_denominator"]
        hist, parents = longest_histogram(body, exact, den)
        packet_masses.append({w: Fraction(count, den) for w, count in hist.items()})
        details[name] = dict(legal_terminal_strings=den, nonzero_marginal_widths=parents,
                             longest_width_count=hist)

    packet = convolve(packet_masses)
    zero = packet[0, 0]
    independence_zero = Fraction(1)
    for mass in packet_masses:
        independence_zero *= mass[0]
    assert zero == independence_zero
    any_hit, multiple = 1 - zero, sum(mass for (panels, _), mass in packet.items() if panels >= 2)
    p_zero_bank = zero ** 399
    return dict(status="passed", certificates=certificates, panels=details,
                exact_distribution=[[k, w, *fraction_json(mass)] for (k, w), mass in sorted(packet.items())],
                feasible_widths=sum(len(row["nonzero_marginal_widths"]) for row in details.values()),
                any_hit_exact=fraction_json(any_hit), any_hit_probability=float(any_hit),
                multiple_exact=fraction_json(multiple), multiple_probability=float(multiple),
                zero_only_bank_probability=float(p_zero_bank))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("oracle", "eyes"))
    stage = parser.parse_args().stage
    start = perf_counter()
    result = dict(enumeration_oracle(), status="passed") if stage == "oracle" else check_eye()
    result["seconds"] = perf_counter() - start
    write_json(OUT / f"exact_packet_{stage}.json", result)
    print({k: v for k, v in result.items() if isinstance(v, (int, float, str))})


if __name__ == "__main__":
    main()
