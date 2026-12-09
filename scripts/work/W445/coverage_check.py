"""Independently verify the exposed geometry fits and prove new-root capacities."""

from bisect import bisect_left
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate, combinations
import json
from math import comb
import time

from coverage import longest_chain
from exposure_replay import verify_balanced
from omission_replay import bitset_candidates
from replay import (
    BULK, MARKS, RESULTS, independent_roots, load, rng, sha, words_from_public_book,
)


def source_reservations():
    bundles = (
        load(BULK / "main_truth.json")["editions"],
        load(BULK / "exposure_truth.json")["wide"]["editions"],
        load(BULK / "omission_truth.json")["base"]["editions"],
        load(BULK / "ordinal_truth.json")["base"]["editions"],
    )
    exclude = defaultdict(list)
    for bundle in bundles:
        for edition, packets in bundle.items():
            for packet in packets:
                for (rune, start, _), body in zip(packet["roots"], packet["bodies"]):
                    exclude[edition].append([rune, start, start + body["used_words"]])
    return exclude


def optimal_pack(words, reserved, letters):
    total = 0
    for rune in range(17, 51):
        available = [1] * len(words[rune])
        for number, lo, hi in reserved:
            if number == rune:
                available[lo:hi] = [0] * (hi - lo)
        prefix = [0, *accumulate(map(len, words[rune]))]
        blocked = [0, *accumulate(1 - value for value in available)]
        opt = [0] * (len(available) + 1)
        for start in range(len(available) - 1, -1, -1):
            opt[start] = opt[start + 1]
            end = bisect_left(prefix, prefix[start] + letters, start + 1)
            if end < len(prefix) and blocked[end] == blocked[start]:
                opt[start] = max(opt[start], 1 + opt[end])
        total += opt[0]
    return total


def capacity():
    observed = load(BULK / "coverage_capacity.json")
    earlier = source_reservations()
    verified = {}
    for edition in ("EN", "FI"):
        words = words_from_public_book(edition)[0]
        old = independent_roots(words, rng("20261203409:primary", "roots", edition), 144)
        for letters in map(int, observed):
            amount = optimal_pack(words, earlier[edition] + old, letters)
            assert amount == observed[str(letters)][edition]
            verified.setdefault(letters, {})[edition] = amount
    assert all(min(by_edition.values()) < 288 for by_edition in verified.values())
    return verified


def ranks(tapes):
    return {label: i for i, label in enumerate(dict.fromkeys(label for tape in tapes for label in tape))}


def groups_from_counts(training, order):
    signatures = dict.fromkeys(order, 0)
    radix = 1 + max(map(len, training))
    for index, tape in enumerate(training):
        contribution = radix ** index
        for label in tape:
            signatures[label] += contribution
    groups = defaultdict(list)
    for role in combinations(order, 3):
        groups[sum(signatures[letter] for letter in role)].append(role)
    return groups


def paired_ends(tape):
    positions = defaultdict(list)
    for position, symbol in enumerate(tape):
        positions[symbol].append(position)
    return positions


def endpoints_dp(tape, endings, a, b):
    # A previous interval is compatible only if it ended before the new A site.
    sites = sorted(pos for label in b for pos in endings.get(label, ()))
    opt = [0]
    for end in sites:
        value = opt[-1]
        for start in range(max(0, end - 4), end - 1):
            if tape[start] in a:
                value = max(value, 1 + opt[bisect_left(sites, start)])
        opt.append(value)
    return opt[-1]


def complete_certificate(training):
    order = ranks(training)
    groups = groups_from_counts(training, order)
    comparisons = sum(comb(len(group), 2) for group in groups.values())
    if comparisons > 100_000_000:
        return None, {"capped": True, "comparisons": comparisons}
    options = 0
    admitted = 0
    positions = [paired_ends(tape) for tape in training]
    radix = 1 + max(map(len, training))
    best = None
    selected = ((), ())
    for signature, group in groups.items():
        if len(group) < 2:
            continue
        singles = Counter(letter for role in group for letter in role)
        doubles = Counter(pair for role in group for pair in combinations(role, 2))
        options += sum(len(group) - sum(singles[label] for label in role)
                       + sum(doubles[pair] for pair in combinations(role, 2)) - 1 for role in group)
        # Equality of the margins makes the earliest occupied body common to all roles in this bucket.
        body = 0
        while signature % radix == 0:
            signature //= radix
            body += 1
        first = {role: tuple(sorted(pos for symbol in role
                                    for pos in positions[body].get(symbol, ())[:2])[:2])
                 for role in group}
        for a, b in combinations(group, 2):
            first_a, *more_a = first[a]
            first_b = first[b][0]
            if not 2 <= first_b - first_a <= 4 or (more_a and first_b >= more_a[0]):
                continue
            if len(set(a + b)) < 6:
                continue
            a_set, b_set = set(a), set(b)
            matches = 0
            for tape, endings in zip(training, positions):
                value = endpoints_dp(tape, endings, a_set, b_set)
                if 2 * value != sum(x in a_set or x in b_set for x in tape):
                    break
                matches += value
            else:
                admitted += 1
                entry = -matches, tuple(order[label] for label in a + b)
                if best is None or entry < best:
                    best, selected = entry, (a, b)
    return selected, {"capped": False, "comparisons": comparisons, "menu": options, "admitted": admitted,
                      "matches": -best[0] if best else 0, "discards": 0}


def partial_certificate(training):
    order = ranks(training)
    appearance = list(map(Counter, training))
    positions = [paired_ends(tape) for tape in training]
    menu = 0
    admitted = 0
    best = None
    selected = ((), ())
    for a, b in bitset_candidates(training):
        menu += 1
        exact = 0
        residual = 0
        a_set, b_set = set(a), set(b)
        for tape, counts, endings in zip(training, appearance, positions):
            match_count = endpoints_dp(tape, endings, a_set, b_set)
            exact += match_count
            residual += sum(counts[label] for label in a + b) - 2 * match_count
            if residual > 2:
                break
        else:
            admitted += 1
            entry = -exact, residual, tuple(order[label] for label in a + b)
            if best is None or entry < best:
                best = entry
                selected = a, b
    return selected, {"capped": False, "menu": menu, "admitted": admitted,
                      "matches": -best[0] if best else 0, "discards": best[1] if best else 0}


def main():
    start = time.monotonic()
    tpath = BULK / "coverage_exposed_tapes.json"
    score_path = BULK / "coverage_exposed_balanced.json"
    seal = (BULK / "coverage_exposed_balanced.sha256").read_text().strip()
    assert seal == sha(score_path)
    scored = load(score_path)
    assert sha(tpath) == scored["input_sha256"]
    opaque = load(tpath)
    truth = load(BULK / "coverage_exposed_truth.json")
    homophone = load(RESULTS / "homophone_replay.json")["rows"]
    homophone_tapes = load(BULK / "homophone_tapes.json")
    homophone_truth = load(BULK / "homophone_truth.json")
    exposure = load(BULK / "exposure_truth.json")
    omission = load(RESULTS / "omission_replay.json")["rows"]
    omission_truth = load(BULK / "omission_truth.json")
    omission_tapes = load(BULK / "omission_tapes.json")

    output = {}
    for ticket, (prior, kind) in truth["lookup"].items():
        incoming = opaque[ticket]
        tapes = incoming["tapes"]
        training = [tape[24:] for tape in tapes[:6]]
        if kind == "homophone":
            old = homophone[prior]
            original_ticket, mode = homophone_truth["lookup"][prior]
            assert tapes == homophone_tapes[prior] and not incoming["bounded"]
            base, profile = exposure["lookup"][original_ticket]
            assert profile == "wide"
            edition, packet, arm = exposure["wide"]["lookup"][base]
            naming = exposure["wide"]["editions"][edition][packet]["naming"]
            role_fit, details = complete_certificate(training)
        else:
            old = omission[prior]["bounded"]
            mode = "omission"
            base, condition = omission_truth["lookup"][prior]
            assert condition == "both" and tapes == omission_tapes[prior] and incoming["bounded"]
            edition, packet, arm = omission_truth["base"]["lookup"][base]
            naming = omission_truth["base"]["editions"][edition][packet]["naming"]
            role_fit, details = partial_certificate(training)
        row = scored["records"][ticket]
        assert all(row[field] == value for field, value in details.items())
        if details["capped"]:
            result = details.copy()
        else:
            wanted = ([naming[tag] for tag in MARKS[:3]], [naming[tag] for tag in MARKS[3:]])
            a, b = map(set, role_fit)
            assert sum(longest_chain(tape, a, b, opening=0) for tape in training) == details["matches"]
            recipe = role_fit, details["matches"], details["menu"]
            result = verify_balanced(tapes, row, wanted, mode, choose=lambda _: recipe)
        result.update(edition=edition, packet=packet, arm=arm, profile=mode, **details)
        result["previous"] = {"call": old["call"], "truth": old["truth"]}
        output[ticket] = result
    verified = capacity()
    with (RESULTS / "geometry_refit.json").open("x", encoding="utf-8") as file:
        json.dump({"seal": seal, "capacities": verified, "rows": output}, file,
                  separators=(",", ":"), sort_keys=True)
        file.write("\n")
    print(f"{len(output)} geometry fits and {len(verified) * 2} packing capacities checked "
          f"in {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
