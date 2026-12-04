"""Exact reference-source no-double census and nine-window packing."""

from collections import Counter
import itertools
import json
import random
import time

from model import LENGTHS, MENU, MODULUS, OUT
from run import encode_text, text_of, verified_books

RELABEL_SEED = 20261204024621
DRAWS = 39


def good_spans(length, bad_edges):
    cuts = [0] + [t + 1 for t in bad_edges] + [length]
    return list(zip(cuts, cuts[1:]))


def start_count(spans, length):
    return sum(max(0, end - start - length + 1) for _, start, end in spans)


def verify_start_counts(corpus, traces, counts):
    for length, count in counts.items():
        total = 0
        for rune, row in corpus.items():
            bad = set(traces[rune])
            prefix = list(itertools.accumulate((int(t in bad) for t in range(len(row) - 1)), initial=0))
            total += sum(
                prefix[start + length - 1] == prefix[start]
                for start in range(len(row) - length + 1)
            )
        assert total == count


def packing(spans, lengths):
    # A bin is a maximal clean span. Place the nine labeled widths into bins
    # by exact subset sum; within a bin the windows can be placed consecutively.
    spans = sorted(spans, key=lambda span: span[2] - span[1], reverse=True)
    full = (1 << len(lengths)) - 1
    widths = [
        sum(length for bit, length in enumerate(lengths) if (mask >> bit) & 1)
        for mask in range(full + 1)
    ]
    witnesses = {0: []}
    for rune, start, end in spans:
        legal_subsets = [mask for mask, width in enumerate(widths) if 0 < width <= end - start]
        if not legal_subsets:
            break
        for used, old in list(witnesses.items()):
            for subset in legal_subsets:
                if used & subset or used | subset in witnesses:
                    continue
                new = old.copy()
                pos = start
                for bit, length in enumerate(lengths):
                    if (subset >> bit) & 1:
                        new.append((bit, rune, pos, pos + length))
                        pos += length
                witnesses[used | subset] = new
        if full in witnesses:
            break
    best = max(witnesses, key=lambda mask: bin(mask).count("1"))
    return sorted(witnesses[best])


def verify_packing(witness, corpus, clock):
    used = set()
    for bit, rune, start, end in witness:
        assert end - start == LENGTHS[bit]
        cells = {(rune, i) for i in range(start, end)}
        assert not cells & used
        used.update(cells)
        cipher = encode_text(text_of(corpus[rune][start:end]), clock)
        assert all(a != b for a, b in zip(cipher, cipher[1:]))


def replay_tiny_packing():
    # Independent exhaustive increment/decrement oracle on bin capacities.
    rng = random.Random(RELABEL_SEED + 1)

    def max_count(capacities, lengths):
        if not lengths:
            return 0
        count = max_count(capacities, lengths[1:])
        for i, size in enumerate(capacities):
            if size >= lengths[0]:
                changed = list(capacities)
                changed[i] -= lengths[0]
                count = max(count, 1 + max_count(changed, lengths[1:]))
        return count

    for _ in range(120):
        capacities = [rng.randrange(1, 13) for _ in range(rng.randrange(1, 5))]
        lengths = [rng.randrange(1, 9) for _ in range(rng.randrange(1, 7))]
        spans = [(number, 0, capacity) for number, capacity in enumerate(capacities)]
        assert len(packing(spans, lengths)) == max_count(capacities, lengths)
    return 120


def relabel_controls(corpus, language, clocks, rng):
    inventory = list(range(1, 26 if language == "EN" else 29))
    natural = Counter(pair for body in corpus.values() for pair in zip(body, body[1:]))
    controls = {clock.label: [] for clock in clocks}
    for _ in range(DRAWS):
        shuffled = inventory.copy()
        rng.shuffle(shuffled)
        rename = dict(zip(inventory, shuffled))
        rename.update({0: 0, 29: 29})
        for clock in clocks:
            factor = pow(clock.count, clock.sign, MODULUS)
            controls[clock.label].append(sum(
                n for (a, b), n in natural.items()
                if rename[a] == factor * rename[b] % MODULUS
            ))
    return controls


def census(corpus, clock):
    factor = pow(clock.count, clock.sign, MODULUS)
    traces = {}
    spans = []
    collision_types = Counter()
    for rune, row in corpus.items():
        bad = [i for i, (a, b) in enumerate(zip(row, row[1:])) if a == factor * b % MODULUS]
        cipher = encode_text(text_of(row), clock)
        assert bad == [i for i, (a, b) in enumerate(zip(cipher, cipher[1:])) if a == b]
        traces[rune] = bad
        collision_types.update(text_of(row[i:i + 2]) for i in bad)
        spans.extend((rune, start, end) for start, end in good_spans(len(row), bad))
    lengths = set(LENGTHS) | set(range(165, 174))
    counts = {length: start_count(spans, length) for length in sorted(lengths)}
    verify_start_counts(corpus, traces, counts)
    witness = packing(spans, LENGTHS)
    verify_packing(witness, corpus, clock)
    return {
        "rune_characters": sum(map(len, corpus.values())),
        "within_rune_bigrams": sum(len(row) - 1 for row in corpus.values()),
        "forbidden_bigrams": sum(collision_types.values()),
        "by_type": collision_types.most_common(),
        "max_clean_span": max(end - start for _, start, end in spans),
        "clean_starts": counts,
        "max_panel_packing": len(witness),
        "packing_witness": witness,
    }


def main():
    start = time.perf_counter()
    books, book_hashes = verified_books()
    rng = random.Random(RELABEL_SEED)
    clocks = [clock for clock, rotation, *_ in MENU if rotation == 0]
    tiny = replay_tiny_packing()
    results = {}
    for language, corpus in books.items():
        controls = relabel_controls(corpus, language, clocks, rng)
        results[language] = {
            clock.label: dict(census(corpus, clock), relabel_forbidden=controls[clock.label])
            for clock in clocks
        }
    receipt = {
        "books": book_hashes, "relabel_seed": RELABEL_SEED, "relabels_per_language": DRAWS,
        "tiny_packing_oracles": tiny, "source_capacity": results,
        "wall_seconds": time.perf_counter() - start,
    }
    destination = OUT / "source_capacity.json"
    destination.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    print(f"{destination.relative_to(OUT)}  {receipt['wall_seconds']:.3f}s")


if __name__ == "__main__":
    main()
