"""Transfer the frozen one-edit ordering to fresh banks and shorter phases."""
import argparse
from collections import Counter
from itertools import permutations
from random import Random
import time

from dose import gap_profile, independently_grouped, count_bits
from main import TRIPLET
from model import (
    BULK, E4, RESULTS, W4, WIDTH, digest, draw_base, draw_sources, draw_swaps,
    encode, get, pull_tables, put, read_runes, replace, utc,
)
from observe import physical_check, rejoin_proxy, validate_key
from phase import powers_of_shuffle
from rank_control import assignment, strict_order

PHASES = (0, 1, 2, 4, 8, 16)
DOSES = (128, 256)
N_BASES = 128
EDIT = 15
RANK_ORDERS = (4, 3, 1), (1, 3, 4)
KEYS = tuple(
    name for n in DOSES for name in (*[f"{n}/{phase}/rejoins" for phase in PHASES], f"{n}/gap_xor")
)


def source_panels(runes, bank):
    sources = []
    for episode in range(DOSES[-1]):
        d = bank * DOSES[-1] + episode
        plain, donor, _ = draw_sources(runes, "transfer", d)
        other = Random(f"W210/transfer/edit/{d}").randrange(25)
        if other >= donor[EDIT]:
            other += 1
        edited = replace(donor, EDIT, (other,))
        left = replace(plain[E4][:40 + WIDTH], 40, donor)
        rights = tuple(
            replace(plain[W4][:40 + phase + WIDTH], 40 + phase, edited) for phase in PHASES
        )
        sources.append((left, rights))
    return sources


def count_rejoins(left_source, left_cipher, right_source, right_cipher, phase):
    plain_slots, cipher_slots = [()] * 9, [()] * 9
    plain_slots[E4], plain_slots[W4] = left_source, right_source
    cipher_slots[E4], cipher_slots[W4] = left_cipher, right_cipher
    hits, opportunities = rejoin_proxy(plain_slots, cipher_slots, (40, 40 + phase))
    left_prefix, right_prefix = left_source[:40], right_source[phase:40 + phase]
    assert left_prefix != right_prefix and opportunities == WIDTH
    equalities = sum(x == y for x, y in zip(left_cipher[40:], right_cipher[40 + phase:]))
    assert equalities == hits
    return hits


def episode(base, swaps, actions, panel, audit, counters):
    left_source, rights = panel
    left = encode(base, actions, left_source)
    if audit:
        physical_check(base, swaps, left_source, left)
    left_window = left[40:]
    left_mask, left_first = gap_profile(left_window)
    assert (left_mask, left_first) == independently_grouped(left_window)
    scores = []
    reference_right = None
    size = len(left)
    for phase, right_source in zip(PHASES, rights):
        right = encode(base, actions, right_source)
        size += len(right)
        if audit:
            physical_check(base, swaps, right_source, right)
        right_window = right[40 + phase:]
        mask, first = independently_grouped(right_window)
        if reference_right is None:
            reference_right = mask, first
            assert reference_right == gap_profile(right_window)
        else:
            assert reference_right == (mask, first)
        scores.append(count_rejoins(left_source, left, right_source, right, phase))

    counters["bodies"] += 1 + len(PHASES)
    counters["characters"] += size
    counters["phase_gap_checks"] += len(PHASES) - 1
    if audit:
        counters["physical_bodies"] += 1 + len(PHASES)
        counters["physical_characters"] += size
    return [*scores, count_bits(left_mask ^ reference_right[0])]


def zero_check(base, source_panel):
    actions = (base.shuffle,) * len(base.readers)
    left_source, rights = source_panel
    left = encode(base, actions, left_source)
    powers = powers_of_shuffle(base.shuffle)
    for phase, right_source in zip(PHASES, rights):
        right = encode(base, actions, right_source)
        slot_count = sum(base.readers[x] == powers[phase][base.readers[y]]
                         for x, y in zip(left_source[40:], right_source[40 + phase:]))
        assert slot_count == count_rejoins(left_source, left, right_source, right, phase)
        if phase == 0:
            assert slot_count == 29


def generate():
    started = time.perf_counter()
    observations = []
    truth = []
    counters = Counter()
    runes = read_runes()
    for bank in range(N_BASES):
        if time.perf_counter() - started > 900:
            raise TimeoutError(f"UNKNOWN: transfer cap after {bank}/{N_BASES} bases")
        base = draw_base("transfer", bank)
        panels = source_panels(runes, bank)
        zero_check(base, panels[0])
        counters["k0_phase_cases"] += len(PHASES)
        class_order = list(TRIPLET)
        Random(f"W210/transfer/order/{bank}").shuffle(class_order)
        for group, k in enumerate(class_order):
            swaps, _ = draw_swaps(base, "transfer", bank, k)
            counters["legal_checks"] += validate_key(base, swaps, k)
            actions = pull_tables(base, swaps)
            totals = [0] * (len(PHASES) + 1)
            nested = []
            for n, panel in enumerate(panels, 1):
                audit = n <= 2 or n % 32 == 0
                scores = episode(base, swaps, actions, panel, audit, counters)
                for j, score in enumerate(scores):
                    totals[j] += score
                if n in DOSES:
                    nested.extend(totals)
            opaque = f"{bank:03d}-{group}"
            observations.append({"id": opaque, "bank": bank, "values": nested})
            truth.append({"id": opaque, "class": k})
        if (bank + 1) % 16 == 0:
            print(f"W210 short-shift transfer {bank + 1}/{N_BASES} at {utc()}", flush=True)

    put(BULK / "transfer_observations.json", observations)
    put(BULK / "transfer_answers.json", truth)
    put(RESULTS / "transfer_generation.json", {
        "utc": utc(),
        "seconds": time.perf_counter() - started,
        "counters": dict(counters),
        "sha256": {part: digest(BULK / f"transfer_{part}.json") for part in ("observations", "answers")},
    })


def freeze():
    path = BULK / "transfer_observations.json"
    values = get(path)
    reference = {(row["bank"], int(row["id"].split("-")[1])): row["values"] for row in values}
    predictions = {}
    for i, key in enumerate(KEYS):
        intended = RANK_ORDERS[1] if key.endswith("gap_xor") else RANK_ORDERS[0]
        per_bank = []
        for bank in range(N_BASES):
            scores = [reference[bank, group][i] for group in range(len(TRIPLET))]
            ordered = strict_order(scores)
            prediction = assignment(intended, ordered)
            assert prediction is None or all(
                (scores[a] < scores[b]) == (intended.index(prediction[a]) < intended.index(prediction[b]))
                for a, b in permutations(range(len(TRIPLET)), 2)
            )
            per_bank.append(prediction)
        predictions[key] = per_bank
    target = RESULTS / "transfer_seal.json"
    put(target, {"utc": utc(), "scores_sha256": digest(path), "predictions": predictions})
    print(f"Sealed {len(predictions)} transfer settings. SHA-256 {digest(target)}")


def compare(a, b, targets):
    results = Counter()
    for x, y, known in zip(a, b, targets):
        if x is None or y is None:
            results["abstained"] += 1
        elif x == y:
            results["both_correct" if x == known else "same_wrong"] += 1
        else:
            results["different_orders"] += 1
    return dict(results)


def judge(checksum):
    seal_path = RESULTS / "transfer_seal.json"
    assert digest(seal_path) == checksum
    sealed = get(seal_path)
    assert sealed["scores_sha256"] == digest(BULK / "transfer_observations.json")
    path = BULK / "transfer_answers.json"
    assert get(RESULTS / "transfer_generation.json")["sha256"]["answers"] == digest(path)
    labels = {row["id"]: row["class"] for row in get(path)}
    truth = [[labels[f"{bank:03d}-{group}"] for group in range(len(TRIPLET))]
             for bank in range(N_BASES)]
    predictions = sealed["predictions"]
    counts = {key: sum(a == b for a, b in zip(values, truth)) for key, values in predictions.items()}
    active = {key: [(i, tuple(x)) for i, x in enumerate(values) if x]
              for key, values in predictions.items()}
    rng = Random("W210/transfer/rank-null")
    admissible = tuple(permutations(TRIPLET))
    maxima = Counter()
    for _ in range(1999):
        labels = rng.choices(admissible, k=N_BASES)
        maximum = max(sum(labels[i] == answer for i, answer in values) for values in active.values())
        maxima[maximum] += 1
    joint = {}
    for dose in DOSES:
        gap = f"{dose}/gap_xor"
        for phase in PHASES:
            hit = f"{dose}/{phase}/rejoins"
            if min(counts[gap], counts[hit]) >= 96:
                joint[hit] = compare(predictions[hit], predictions[gap], truth)
    results = {
        "utc": utc(), "seal_sha256": checksum, "triplets": counts, "powered_comparisons": joint,
        "abstentions": {key: x.count(None) for key, x in predictions.items()},
        "label_null_max_histogram": dict(maxima),
        "adjusted_tail": {
            key: (1 + sum(n for maximum, n in maxima.items() if maximum >= observed)) / 2000
            for key, observed in counts.items()
        },
    }
    put(RESULTS / "transfer_results.json", results)
    print(results["triplets"])
    print("Both powered:", joint)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "seal", "judge"))
    parser.add_argument("--seal")
    args = parser.parse_args()
    if args.stage == "generate":
        generate()
    elif args.stage == "seal":
        freeze()
    else:
        judge(args.seal)
