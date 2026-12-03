"""Rank fresh packets against two uniform Euler banks and two selectors."""

import math
import random
import sys
from collections import Counter

from decoys import (
    BOOK_NUMBERS,
    GENERATED,
    LENGTHS,
    RESULTS,
    ROOT,
    TOLERANCE,
    LanguageModel,
    WindowDraws,
    book_runes,
    control_invariants,
    file_hash,
    read_json,
    table,
    write_json,
)

sys.path.insert(0, str(ROOT / "scripts"))
from lag4_isomorph_precision import EulerSampler, exact_trails, tree_enumeration

DRAWS = 63
FIXTURES = ("ABACABCB", "ABACBCA", "ABCACBA", "AABAAB", "ABCD")


def audit_sampler():
    rng = random.Random(8950201)
    receipts = []
    for source in FIXTURES:
        sampler = EulerSampler(source)
        expected = exact_trails(source)
        tree_count, weights = tree_enumeration(source)
        assert weights.keys() == expected and len(set(weights.values())) == 1
        observed = Counter(tuple(sampler.draw(rng)) for _ in range(4096))
        assert observed.keys() == expected
        variation = 0.5 * math.fsum(abs(observed[body] / 4096 - 1 / len(expected)) for body in expected)
        assert variation <= 0.08
        receipts.append(dict(
            source=source,
            distinct_trails=len(expected),
            trees=tree_count,
            common_enumeration_weight=next(iter(weights.values())),
            draws=4096,
            total_variation=variation,
        ))
    return receipts


def spell(trail, order):
    if order == 2:
        return "".join(trail)
    return trail[0] + "".join(pair[-1] for pair in trail[1:])


def make_bank(original, order, rng):
    samplers = [
        EulerSampler(body if order == 2 else [body[i : i + 2] for i in range(len(body) - 1)])
        for body in original
    ]
    packets, attempts = [], []
    for _ in range(DRAWS):
        controls, tries = [], []
        for source, sampler in zip(original, samplers):
            for attempt in range(1, 33):
                control = spell(sampler.draw(rng, verify=False), order)
                if control != source:
                    break
            else:
                attempt = None
            control_invariants(source, control, order)
            controls.append(control)
            tries.append(attempt)
        packets.append(controls)
        attempts.append(tries)
    return packets, attempts


def changes(original, control):
    return sum(a != b for left, right in zip(original, control) for a, b in zip(left, right))


def summarize_packet(original, bank, attempts, score_model):
    truth = score_model.packet(original)
    body_scores = [[score_model.score(body) for body in packet] for packet in bank]
    totals = list(map(math.fsum, body_scores))
    joint = max(range(DRAWS), key=totals.__getitem__)
    body_indices = [max(range(DRAWS), key=lambda k: body_scores[k][i]) for i in range(len(LENGTHS))]
    joined = [bank[index][i] for i, index in enumerate(body_indices)]
    joined_total = math.fsum(body_scores[index][i] for i, index in enumerate(body_indices))
    return dict(
        natural_score=truth,
        first_margin=truth - totals[0],
        joint_slot=joint,
        joint_margin=truth - totals[joint],
        body_slots=body_indices,
        assembled_margin=truth - joined_total,
        first_changes=changes(original, bank[0]),
        joint_changes=changes(original, bank[joint]),
        assembled_changes=changes(original, joined),
        distinct_packets=len(set(map(tuple, bank))),
        distinct_bodies=[len(set(column)) for column in zip(*bank)],
        unchanged_bodies=sum(attempt is None for series in attempts for attempt in series),
        first_attempts=sum(attempt == 1 for series in attempts for attempt in series),
    )


def ternary(margins):
    return dict(
        wins=sum(diff > TOLERANCE for diff in margins),
        losses=sum(diff < -TOLERANCE for diff in margins),
        ties=sum(abs(diff) <= TOLERANCE for diff in margins),
    )


def main():
    primary = read_json(RESULTS / "paired.json")
    sampler_audit = audit_sampler()
    full, compact = {}, {}
    for language, number in BOOK_NUMBERS.items():
        runes, _ = book_runes(language)
        baseline = primary["books"][language]["rows"]
        windows = WindowDraws(runes[25:], (offset for row in baseline for offset in row["offsets"]))
        seeds = {name: seed + number for name, seed in (("source", 8920000), ("2", 8930000), ("3", 8940000))}
        rngs = {name: random.Random(seed) for name, seed in seeds.items()}
        models = {n: LanguageModel(runes[:25], n) for n in (1, 2, 3, 4)}
        all_packets, results = [], []
        for _ in range(16):
            picked = [windows.draw(width, rngs["source"]) for width in LENGTHS]
            original, offsets = zip(*picked)
            full_packet = dict(original=original, offsets=offsets, controls={})
            row = dict(offsets=offsets, controls={})
            for order in (2, 3):
                bank, attempts = make_bank(original, order, rngs[str(order)])
                # All decoys tie the lower-order scores because each full table is exact.
                for src in original:
                    for k in range(1, order + 1):
                        assert sum(table(src, k).values()) == len(src) - k + 1
                arms = summarize_packet(original, bank, attempts, models[order + 1])
                assembled = [bank[index][i] for i, index in enumerate(arms["body_slots"])]
                assert all(models[k].packet(assembled) == models[k].packet(original) for k in range(1, order + 1))
                full_packet["controls"][str(order)] = dict(bank=bank, attempts=attempts)
                row["controls"][str(order)] = arms
            all_packets.append(full_packet)
            results.append(row)
        full[language] = all_packets
        summaries = {}
        for order in ("2", "3"):
            rows = [row["controls"][order] for row in results]
            summaries[order] = dict(
                **{selector: ternary([row[f"{selector}_margin"] for row in rows]) for selector in ("first", "joint", "assembled")},
                most_competitive=min(range(len(rows)), key=lambda k: rows[k]["assembled_margin"]),
                first_quarter_changed=sum(4 * row["first_changes"] >= sum(LENGTHS) for row in rows),
            )
        compact[language] = dict(seeds=seeds, packets=results, summary=summaries)
    path = GENERATED / "uniform_banks.json"
    write_json(path, full)
    write_json(RESULTS / "uniform_banks.json", dict(
        batches=compact,
        bank_draws=DRAWS,
        bank_data_sha256=file_hash(path),
        bank_data_bytes=path.stat().st_size,
        sampler_source_sha256=file_hash(ROOT / "scripts/lag4_isomorph_precision.py"),
        sampler_audit=sampler_audit,
    ))


if __name__ == "__main__":
    main()
