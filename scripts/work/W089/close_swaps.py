"""Exhaust exact-table, two-position changes near the original book windows."""

import itertools
import math
import random
from collections import Counter

from decoys import BOOK_NUMBERS, GENERATED, LENGTHS, RESULTS, TOLERANCE, LanguageModel, WindowDraws, file_hash, write_json
from verify_main import PositionalModel, counts, load, parse, replay_window


ORDERS = range(2, 7)


def swap(text, i, j):
    return text[:i] + text[j] + text[i + 1:j] + text[i] + text[j + 1:]


def local_delta(original, changed, i, j, order):
    starts = set(range(max(0, i - order + 1), min(i, len(original) - order) + 1))
    starts.update(range(max(0, j - order + 1), min(j, len(original) - order) + 1))
    delta = Counter(changed[start:start + order] for start in starts)
    delta.subtract(original[start:start + order] for start in starts)
    return delta


def scan(body, models):
    alternatives = {order: [] for order in ORDERS}
    for i, j in itertools.combinations(range(1, len(body) - 1), 2):
        if body[i] == body[j]:
            continue
        changed = swap(body, i, j)
        for order in ORDERS:
            if i < order - 1 or j >= len(body) - order + 1:
                break
            if any(local_delta(body, changed, i, j, order).values()):
                break
            delta = local_delta(body, changed, i, j, order + 1)
            gain = math.fsum(n * models[order + 1].log(tuple(gram)) for gram, n in sorted(delta.items()) if n)
            alternatives[order].append((i, j, gain))
    return alternatives


def independent_scan(body, models):
    originals = {n: counts(body, n) for n in ORDERS}
    scores = {n: model.score(body) for n, model in models.items()}
    records = {order: [] for order in ORDERS}
    chars = list(body)
    width = len(chars)
    for i in range(1, width - 2):
        for j in range(i + 1, width - 1):
            if chars[i] == chars[j]:
                continue
            # Compare the incident edge multisets via independent in-place swaps.
            incident = (i - 1, i, j) if j == i + 1 else (i - 1, i, j - 1, j)
            before = sorted((chars[idx], chars[idx + 1]) for idx in incident)
            chars[i], chars[j] = chars[j], chars[i]
            after = sorted((chars[idx], chars[idx + 1]) for idx in incident)
            if before == after:
                changed = "".join(chars)
                assert counts(changed, 2) == originals[2]
                for order in ORDERS:
                    if changed[:order - 1] != body[:order - 1] or changed[1 - order:] != body[1 - order:]:
                        break
                    if order > 2 and counts(changed, order) != originals[order]:
                        break
                    records[order].append((i, j, models[order + 1].score(changed) - scores[order + 1]))
            chars[i], chars[j] = chars[j], chars[i]
    return records


def summarize(body, rows):
    positive = [(i, j, gain) for i, j, gain in rows if gain > TOLERANCE]
    peak = max((gain for _, _, gain in positive), default=0.0)
    choice = next(((i, j, gain) for i, j, gain in positive if gain >= peak - TOLERANCE), None)
    return dict(
        valid=len(rows),
        ties=sum(abs(x[2]) <= TOLERANCE for x in rows),
        positive=len(positive),
        letter_only_positive=sum(body[i] != " " and body[j] != " " for i, j, _ in positive),
        choice=choice,
    )


def main():
    paired = load(RESULTS / "paired.json")
    bank = load(RESULTS / "uniform_banks.json")
    opt = load(RESULTS / "optimized.json")
    contexts = load(RESULTS / "contexts.json")
    books = {}
    for lang, number in BOOK_NUMBERS.items():
        runes, _ = parse(lang)
        previous = [
            paired["books"][lang]["rows"],
            bank["batches"][lang]["packets"],
            opt["books"][lang]["packets"],
            contexts["books"][lang]["packets"],
        ]
        offsets = [offset for packet in itertools.chain.from_iterable(previous) for offset in packet["offsets"]]
        windows = WindowDraws(runes[25:], offsets)
        occupied = [set() for _ in runes[25:]]
        for rune, start, width in offsets:
            occupied[rune].update(range(start, start + width))
        seed = 8990000 + number
        rng = random.Random(seed)
        replay_rng = random.Random(seed)
        models = {n: LanguageModel(runes[:25], n) for n in range(3, 8)}
        replay_models = {n: PositionalModel(runes[:25], n) for n in range(3, 8)}
        packets, originals = [], []
        largest_error = 0.0
        pairs_screened = 0
        for _ in range(16):
            row = dict(offsets=[], orders={n: [] for n in ORDERS})
            selected = []
            for width in LENGTHS:
                body, offset = windows.draw(width, rng)
                assert replay_window(runes[25:], occupied, width, replay_rng) == offset
                pairs_screened += math.comb(width - 2, 2)
                selected.append(body)
                row["offsets"].append(offset)
                candidates = scan(body, models)
                checks = independent_scan(body, replay_models)
                for order in ORDERS:
                    main_rows, replay_rows = candidates[order], checks[order]
                    assert [x[:2] for x in main_rows] == [x[:2] for x in replay_rows]
                    for first, second in zip(main_rows, replay_rows):
                        largest_error = max(largest_error, abs(first[2] - second[2]))
                    stats, verified = summarize(body, main_rows), summarize(body, replay_rows)
                    for key in ("valid", "ties", "positive", "letter_only_positive"):
                        assert stats[key] == verified[key]
                    if stats["choice"] is None:
                        assert verified["choice"] is None
                    else:
                        assert stats["choice"][:2] == verified["choice"][:2]
                    row["orders"][order].append(stats)
            originals.append(selected)
            packets.append(row)
        stats = {}
        for order in ORDERS:
            body_rows = [row["orders"][order] for row in packets]
            gains = [math.fsum(item["choice"][2] for item in rows if item["choice"]) for rows in body_rows]
            stats[order] = dict(
                **{key: sum(item[key] for rows in body_rows for item in rows)
                   for key in ("valid", "ties", "positive", "letter_only_positive")},
                improving_packets=sum(gain > 1e-6 for gain in gains),
                gains=gains,
                changes=[2 * sum(item["choice"] is not None for item in rows) for rows in body_rows],
            )
        strongest = max(range(16), key=stats[6]["gains"].__getitem__)
        for i, (body, row) in enumerate(zip(originals[strongest], packets[strongest]["orders"][6])):
            if row["choice"]:
                left, right, gain = row["choice"]
                print(f"{lang}, order 6, packet {strongest + 1}, body {i + 1}, gain {gain:.6f} nats")
                print(body)
                print(swap(body, left, right))
        assert largest_error < TOLERANCE
        books[lang] = dict(packets=packets, summary=stats, seed=seed, max_gain_error_nats=largest_error,
                           pairs_screened=pairs_screened)
    write_json(RESULTS / "close_swaps.json", dict(books=books))


if __name__ == "__main__":
    main()
