"""Test two central omissions and bound rates over fixed source windows."""

import argparse
import json
from collections import Counter
from fractions import Fraction
from itertools import product
from time import perf_counter, process_time

from forward_audit import Capped as ForwardCapped
from forward_audit import minimum_letters
from hold_model import (
    GAPS, TARGET, canonical, pairwise_after_omission, pairwise_match, physical_outputs, replay,
)
from modulus_and_rates import (
    count_reader_maps, diagrams, partitions_of_outputs, shared_rotating, source_words,
)
from omission import Capped, assign_readers
from opportunity import as_numbers
from screen import RESULTS, record

CPU_LIMIT = 300


def expanded_at(gaps):
    hidden_indices = tuple(gap + index for index, gap in enumerate(gaps))
    for first in range(4):
        for second in range(5 if first == 3 else 4):
            full = list(TARGET)
            for index, hidden in zip(hidden_indices, (first, second)):
                full.insert(index, hidden)
            yield (first, second), hidden_indices, tuple(full)


def offset_minimum(ring, pattern, deadline):
    for source, reduced in diagrams(canonical(pattern), False):
        if process_time() >= deadline:
            raise Capped
        readers, _ = assign_readers(ring, reduced, deadline)
        if readers is not None:
            return len(readers)
    return None


def check_central(deadline):
    rows = []
    for ring, gaps in product((53, 56), ((3, 3), (3, 4), (4, 4))):
        targets = {canonical(pattern): (hidden, positions)
                   for hidden, positions, pattern in expanded_at(gaps)}
        for target, (hidden, hidden_indices) in targets.items():
            summary = dict(ring=ring, gaps=gaps, hidden=hidden, target=target)
            try:
                witness, nodes = minimum_letters(ring, target, deadline)
                expected = offset_minimum(ring, target, deadline)
            except (Capped, ForwardCapped):
                summary.update(status="UNKNOWN")
            else:
                actual = witness["letters"] if witness is not None else None
                assert actual == expected, (ring, gaps, hidden, actual, expected)
                if witness is not None:
                    readers = witness["readers"] + (0,) * (83 - ring - actual)
                    holders = tuple(range(ring, 83))
                    trace, _ = replay(ring, readers, holders, witness["source"], tuple(range(83)))
                    projected = tuple(value for index, value in enumerate(trace) if index not in hidden_indices)
                    assert canonical(projected) == TARGET and canonical(trace) == target
                    witness.update(full_deck_output=trace, hidden_indices=hidden_indices)
                summary.update(status="AGREE", nodes=nodes, witness=witness)
            rows.append(summary)
    return rows


def worst_fixed_source(ring, shared, deadline):
    counts = Counter()
    targets = (TARGET,) if shared else tuple(target for target in partitions_of_outputs() if len(target) == 8)
    for target in targets:
        for word, reduced in diagrams(target, shared):
            if process_time() >= deadline:
                raise Capped
            counts[word] += count_reader_maps(ring, reduced, deadline)
    maximum = Fraction(0)
    winners = []
    for word in source_words(7 if shared else 8):
        active = max(word) + 1
        rate = Fraction(counts[word], ring**active)
        if rate > maximum:
            winners = []
            maximum = rate
        if rate == maximum:
            winners.append(dict(source=word, reader_maps=counts[word], active_letters=active))
    return dict(ring=ring, arm="shared exact" if shared else "private one omission",
                maximum=as_numbers(maximum), winners=winners,
                source_partitions=len(source_words(7 if shared else 8)),
                targets=len(targets))


def replay_maximizers(row, deadline):
    ring = row["ring"]
    shared = row["arm"] == "shared exact"
    checked = []
    for winner in row["winners"]:
        source = winner["source"]
        active = winner["active_letters"]
        holders = tuple(range(ring, ring + active))
        total = hits = 0
        for relative in product(range(ring), repeat=active - 1):
            total += 1
            if total % 4096 == 0 and process_time() >= deadline:
                raise Capped
            readers = (0,) + relative
            if shared:
                hits += pairwise_match(shared_rotating(ring, readers, source))
            else:
                trace = physical_outputs(ring, readers, holders, source)
                hits += any(pairwise_after_omission(trace, gap) for gap in GAPS)
        assert hits * ring == winner["reader_maps"], (ring, winner, hits)
        checked.append(dict(source=source, normalized_maps=total, hit_maps=hits))
    return checked


def audit_shared_with_anchors():
    begin = perf_counter()
    deadline = process_time() + CPU_LIMIT
    receipt = json.loads((RESULTS / "central_gap.json").read_text(encoding="utf-8"))
    row = next(item for item in receipt["opportunity"] if item.get("arm") == "shared exact")
    ring = row["ring"]
    comparisons = []
    for winner in row["winners"]:
        source = winner["source"]
        pins = dict(zip((source[1], source[2], source[4]), (0, 1, 3)))
        assert len(pins) == 3
        active = winner["active_letters"]
        free = [letter for letter in range(active) if letter not in pins]
        tested = hits = 0
        for sites in product(range(ring), repeat=len(free)):
            tested += 1
            if tested % 4096 == 0 and process_time() >= deadline:
                record("shared_anchor_audit.json", dict(status="UNKNOWN", comparisons=comparisons))
                print("Shared anchor replay reached its cap.")
                return
            assignment = {**pins, **dict(zip(free, sites))}
            readers = tuple(assignment[letter] for letter in range(active))
            trace = shared_rotating(ring, readers, source)
            if pairwise_match(trace):
                holders = (ring,) * active
                assert trace == physical_outputs(ring, readers, holders, source)
                hits += 1
        assert hits * ring == winner["reader_maps"], winner
        comparisons.append(dict(source=source, normalized_maps=tested, hit_maps=hits))
    summary = dict(
        status="COMPLETE", cpu_limit=CPU_LIMIT, seconds=perf_counter() - begin,
        sources=len(comparisons), normalized_maps=sum(row["normalized_maps"] for row in comparisons),
        comparisons=comparisons,
    )
    record("shared_anchor_audit.json", summary)
    print(json.dumps({key: value for key, value in summary.items() if key != "comparisons"}))


def main():
    begin = perf_counter()
    deadline = process_time() + CPU_LIMIT
    central = check_central(deadline)
    opportunity = []
    for ring, shared in ((82, True), (53, False), (56, False)):
        try:
            row = worst_fixed_source(ring, shared, deadline)
        except Capped:
            row = dict(ring=ring, shared=shared, status="UNKNOWN")
        opportunity.append(row)
    for row in opportunity:
        if "maximum" not in row:
            continue
        try:
            row["literal_calibration"] = replay_maximizers(row, deadline)
        except Capped:
            row["literal_calibration"] = "UNKNOWN"
    seconds = perf_counter() - begin
    record("central_gap.json", dict(
        cpu_limit=CPU_LIMIT, seconds=seconds, two_omissions=central, opportunity=opportunity,
    ))
    possible = Counter(
        (row["ring"], tuple(row["gaps"])) for row in central if row.get("witness") is not None
    )
    print(json.dumps(dict(
        seconds=seconds,
        complete=sum(row["status"] == "AGREE" for row in central),
        unknown=sum(row["status"] == "UNKNOWN" for row in central),
        nonempty=[(*setting, count) for setting, count in sorted(possible.items())],
        opportunity=[(row["ring"], row["maximum"]["approximate"], len(row["winners"]))
                     for row in opportunity if "maximum" in row],
        literal_maps=sum(check["normalized_maps"] for row in opportunity
                         for check in row.get("literal_calibration", ())
                         if isinstance(check, dict)),
    )))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shared-anchor-audit", action="store_true")
    if parser.parse_args().shared_anchor_audit:
        audit_shared_with_anchors()
    else:
        main()
