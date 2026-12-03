#!/usr/bin/env python3
"""Check one physical separator permutation with flexible ordinary exchanges."""

import argparse
from collections import Counter, defaultdict
from itertools import permutations, product
import json
from pathlib import Path
import random

from coupled_runs import (
    CENTRAL, EXCHANGE, UNSET, PinConflict, Witness, build_shared_count, card_locations,
    complete_partition, deck_from_partition, destination_partition, independent_reset,
    merge_pins, pins_for_runs, push,
)
from experiment import CAPACITY, J_SITE, RESULTS, SCRATCH, SITES, bank, digest, read_json
from experiment import timed_phase, utc, write_json
from reset_experiment import EDITION_LIMIT, commit_hard_packets
from short_runs import max_run
from spacing import routes_for_mask
from transport import A, B, Transports, replay_support


def separator_with_counts(matrix, capacity):
    """Choose one deterministic bijection realizing the entire count table."""
    slots = [iter(range(bank_index * capacity, (bank_index + 1) * capacity)) for bank_index in (0, 1)]
    slots.append(iter((2 * capacity,)))
    return tuple(next(slots[dest]) for row in matrix for dest, amount in enumerate(row) for _ in range(amount))


def match_reset_slots(before, after, separator, capacity):
    """Match individual cards directly to physical reset sites by augmentation."""
    allowed = [
        [site for site, dest in enumerate(separator)
         if origin in (UNSET, site // capacity) and target in (UNSET, dest // capacity)]
        for origin, target in zip(before, after)
    ]
    deck = [UNSET] * len(separator)

    def place(card, searched):
        for site in allowed[card]:
            if site in searched:
                continue
            searched.add(site)
            if deck[site] == UNSET or place(deck[site], searched):
                deck[site] = card
                return True
        return False

    for card in sorted(range(len(deck)), key=lambda label: len(allowed[label])):
        if not place(card, set()):
            return None
    return deck


def owner_domains(pins):
    return [7 if value == UNSET else 1 << value for value in pins]


def plan_before_separator(coarse, desired_after, separator):
    """Keep the exchanged banks and place each card in its required Q category."""
    origins = defaultdict(list)
    for site, target in enumerate(separator):
        origins[bank(site), bank(target)].append(site)
    before = [UNSET] * len(SITES)
    for site, glyph in enumerate(coarse):
        target = origins[bank(site), desired_after[glyph]].pop()
        before[target] = glyph
    return before


def fixed_permutation_witness(bodies, masks, route, pins, reset_pins, leading_pins, matrix):
    separator = separator_with_counts(matrix, CAPACITY)
    if leading_pins is not None:
        reset = match_reset_slots(reset_pins, leading_pins, separator, CAPACITY)
        assert reset is not None
    else:
        reset = deck_from_partition(complete_partition(reset_pins))
    all_reads, all_moves = [], []
    for glyphs, spaces, runs in zip(bodies, masks, pins):
        deck = reset
        reads, moves = [], []
        space_index = 0
        for index, glyph in enumerate(glyphs):
            site = deck.index(glyph)
            reads.append(site)
            upcoming = spaces[space_index] if space_index < len(spaces) else len(glyphs) + 1
            if index == upcoming:
                assert site == J_SITE
                move = separator
                space_index += 1
            else:
                assert site in range(CAPACITY)
                if index + 1 == upcoming:
                    coarse = push(deck, EXCHANGE)
                    next_banks = destination_partition(coarse, runs[space_index + 1], matrix, route)
                    eligible = plan_before_separator(coarse, next_banks, separator)
                    positions = card_locations(eligible)
                    move = [positions[card] for card in deck]
                else:
                    move = EXCHANGE
            moves.append(move)
            deck = push(deck, move)
        all_reads.append(reads)
        all_moves.append(moves)
    witness = Witness(reset, all_reads, all_moves)
    replayed = witness.replay(bodies, masks, matrix, require_stationary_separator=True)
    assert replayed["distinct_separator_moves"] == 1
    return dict(witness_sha256=witness.fingerprint(), **replayed)


def independent_leading(bodies, masks, incoming):
    """Intersect the observations right after a leading separator by literal sets."""
    sets = [set(), set(), set()]
    for glyphs, mask in zip(bodies, masks):
        if not mask or mask[0] != 0:
            continue
        sets[1].add(glyphs[0])
        stop = mask[1] if len(mask) > 1 else len(glyphs)
        sets[0].update(glyphs[1:stop:2])
        sets[1].update(glyphs[2:stop:2])
        if len(mask) > 1:
            sets[2].add(glyphs[stop])
        if len(mask) > 2:
            sets[incoming ^ ((stop - 1) % 2)].add(glyphs[mask[2]])
    return (len(sets[0]) <= CAPACITY and len(sets[1]) <= CAPACITY and len(sets[2]) <= 1
            and not (sets[0] & sets[1] or sets[0] & sets[2] or sets[1] & sets[2]))


def within_envelope(matrix, run_limit):
    # After removing the emitted J card from B and holding the next J card
    # separately, each ordinary bank has its parity pins and at most one
    # extra pin from the future separator's required preimage.
    demand = ((run_limit + 1) // 2 + 1, run_limit // 2 + 1)
    return all(matrix[origin][dest] >= demand[dest] for origin in range(2) for dest in range(2))


def fixed_separator_case(bodies, masks, menu, run_limit):
    assert all(max_run(mask, len(glyphs)) <= run_limit for glyphs, mask in zip(bodies, masks))
    assert all(len(mask) >= 2 and all(r > l + 1 for l, r in zip(mask, mask[1:])) for mask in masks)
    baseline = routes_for_mask(bodies, masks, menu.capacity)
    assert baseline
    conflicts, witnesses = {}, []
    support, independently_refuted = 0, 0
    catalog = menu.catalog()
    for incoming, home in enumerate((A, B)):
        if not baseline & (1 << incoming):
            conflicts[incoming] = ["W117 route"]
            continue
        runs = [pins_for_runs(glyphs, mask, incoming) for glyphs, mask in zip(bodies, masks)]
        try:
            reset = merge_pins(panel[0] for panel in runs)
        except PinConflict as exc:
            assert not independent_reset(bodies, masks, incoming)
            conflicts[incoming] = ["reset", *exc.args[0]]
            continue
        assert independent_reset(bodies, masks, incoming)
        leading = [panel[1] for mask, panel in zip(masks, runs) if mask[0] == 0]
        if leading:
            try:
                own_leading = merge_pins(leading)
            except PinConflict as exc:
                assert not independent_leading(bodies, masks, incoming)
                conflicts[incoming] = ["leading", *exc.args[0]]
                continue
            assert independent_leading(bodies, masks, incoming)
            domains = owner_domains(reset), owner_domains(own_leading)
            own_support = menu.hall_support(*domains) & sum(menu.indices[home])
            assert own_support == replay_support(menu, *domains) & sum(menu.indices[home])
            if not own_support:
                conflicts[incoming] = ["leading transport"]
                for i, bit in enumerate(menu.indices[home], incoming * menu.capacity):
                    assert bit == 1 << i
                    sep = separator_with_counts(catalog[i], menu.capacity)
                    assert match_reset_slots(reset, own_leading, sep, menu.capacity) is None
                    independently_refuted += 1
                continue
        else:
            own_leading = None
            own_support = sum(menu.indices[home])

        support |= own_support
        for i in range(incoming * menu.capacity, (incoming + 1) * menu.capacity):
            if not own_support & (1 << i) or not within_envelope(catalog[i], run_limit):
                continue
            matrix = tuple(map(tuple, catalog[i]))
            witnesses.append(dict(incoming=incoming, matrix=i, **fixed_permutation_witness(
                bodies, masks, incoming, runs, reset, own_leading, matrix,
            )))
            break
    return dict(baseline=baseline, support=hex(support), conflicts=conflicts, witnesses=witnesses,
                leading_bodies=sum(mask[0] == 0 for mask in masks),
                independently_refuted_matrices=independently_refuted)


def audit_pairings():
    """Compare direct site augmentations with all possible small reset decks."""
    counts = {}
    rng = random.Random(2026120313923)
    for capacity in (1, 2):
        cards = 2 * capacity + 1
        menu = Transports(capacity)
        pins = list(product((UNSET, 0, 1, 2), repeat=cards))
        if capacity == 1:
            pairs = list(product(pins, repeat=2))
        else:
            pairs = [(rng.choice(pins), rng.choice(pins)) for _ in range(512)]
        tested = 0
        possible_decks = list(permutations(range(cards)))
        for transport in menu.catalog():
            sep = separator_with_counts(transport, capacity)
            for before, after in pairs:
                exact = any(
                    all(before[card] in (UNSET, site // capacity)
                        and after[card] in (UNSET, sep[site] // capacity)
                        for site, card in enumerate(deck))
                    for deck in possible_decks
                )
                matching = match_reset_slots(before, after, sep, capacity)
                assert (matching is not None) == exact
                tested += 1
        counts[str(capacity)] = tested
    masks = [(0, 3), (0, 3)]
    fail = [[0, 1, 2, 3, 5], [0, 1, 2, 4, 5]]
    good = [[0, 1, 2, 3, 5], [0, 1, 2, 3, 5]]
    menu = Transports(CAPACITY)
    negative = fixed_separator_case(fail, masks, menu, 2)
    positive = fixed_separator_case(good, masks, menu, 2)
    assert int(negative["support"], 16) == 0 and positive["witnesses"]
    assert all(reason[:2] == ["leading", "capacity"] for reason in negative["conflicts"].values())
    for incoming in (0, 1):
        runs = [pins_for_runs(g, m, incoming) for g, m in zip(fail, masks)]
        reset = merge_pins(panel[0] for panel in runs)
        witness = build_shared_count(fail, masks, incoming, runs, reset)
        assert witness.replay(fail, masks, CENTRAL[incoming])["distinct_separator_moves"] > 1
    return dict(tiny_site_match_checks=counts, count_only_control=negative, fixed_control=positive)


def prepare():
    commit_hard_packets("stationary", 2026120313921, 2026120313922, no_adjacent=True,
                        extra_paths=(Path(__file__).resolve(),))


def score():
    audit = audit_pairings()
    menu = Transports(CAPACITY)
    input_path = SCRATCH / "stationary_packets.json"
    frozen = SCRATCH / "stationary_freeze.json"
    commitment = read_json(SCRATCH / "stationary_commitment.json")
    assert digest(input_path) == commitment["public_sha256"]
    assert digest(frozen) == commitment["freeze_sha256"]
    for script, hash_value in read_json(frozen)["code_hashes"].items():
        assert digest(Path(__file__).resolve().with_name(script)) == hash_value
    rows = []
    for i, packet in enumerate(read_json(input_path), 1):
        limit = EDITION_LIMIT[packet["id"][:2]]
        scored = [fixed_separator_case(packet["bodies"], masks, menu, limit)
                  for masks in packet["candidates"]]
        rows.append(dict(id=packet["id"], candidates=scored))
        if i % 12 == 0:
            print("Scored", i, "stationary separator packets", flush=True)
    path = SCRATCH / "stationary_scores.json"
    write_json(path, dict(rows=rows, controls=audit))
    write_json(SCRATCH / "stationary_seal.json",
               dict(sealed_utc=utc(), sha256=digest(path), commitment_sha256=digest(frozen)))


def counts_of(cases):
    metric = Counter()
    for row in cases:
        metric["cases"] += 1
        metric["rejected"] += not int(row["support"], 16)
        metric["witnessed"] += bool(row["witnesses"])
        metric["unknown"] += bool(int(row["support"], 16) and not row["witnesses"])
        metric["physical_emissions"] += sum(item["physical_emissions"] for item in row["witnesses"])
        metric["leading_cases"] += bool(row["leading_bodies"])
        metric["multiple_leading_cases"] += row["leading_bodies"] > 1
        metric["joint_count_conflicts"] += row["independently_refuted_matrices"]
        metric.update("conflict_route_" + group[0].replace(" ", "_") for group in row["conflicts"].values())
    return metric


def grade():
    path = SCRATCH / "stationary_scores.json"
    answers = SCRATCH / "stationary_answers.json"
    seal = read_json(SCRATCH / "stationary_seal.json")
    commitment = read_json(SCRATCH / "stationary_commitment.json")
    assert digest(path) == seal["sha256"] and digest(answers) == commitment["answers_sha256"]
    result = read_json(path)
    original_answers = read_json(SCRATCH / "answers.json")
    assert digest(SCRATCH / "answers.json") == read_json(SCRATCH / "prepare.json")["answers_sha256"]
    menu = Transports(CAPACITY)
    summaries, aggregate = [], {}
    for arm in ("fixed", "varying"):
        truths, decoys = [], []
        for scored, answer, original in zip(result["rows"], read_json(answers), original_answers):
            assert scored["id"] == answer["id"] == original["id"]
            if not scored["id"].endswith(arm):
                continue
            truth = scored["candidates"][answer["answer"]]
            others = [row for i, row in enumerate(scored["candidates"]) if i != answer["answer"]]
            assert len(others) == answer["availability"]["decoys"]
            if arm == "fixed":
                assert truth["witnesses"] and int(truth["support"], 16) & menu.bit_for_matrix(original["count_matrix"])
            summaries.append(dict(id=scored["id"], availability=answer["availability"],
                                  true=truth, decoys=counts_of(others)))
            truths.append(truth)
            decoys.extend(others)
        aggregate[arm] = dict(truth=counts_of(truths), decoys=counts_of(decoys))
    write_json(RESULTS / "stationary_separator.json",
               dict(aggregates=aggregate, packets=summaries, controls=result["controls"], seal=seal,
                    commitment=commitment, frozen=read_json(SCRATCH / "stationary_freeze.json")))
    print(json.dumps(aggregate), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare", "score", "grade"))
    phase = parser.parse_args().phase
    stages = {"prepare": prepare, "score": score, "grade": grade}
    with timed_phase("stationary_" + phase):
        stages[phase]()


if __name__ == "__main__":
    main()
