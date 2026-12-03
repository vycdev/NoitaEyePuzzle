"""Audit source rank support and exercise the selector on all 83 ranks."""

import itertools
import random
import sys
from collections import Counter

import gate
import replay
import solver


PANGRAMS = (
    "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG",
    "PACK MY BOX WITH FIVE DOZEN LIQUOR JUGS",
    "SPHINX OF BLACK QUARTZ JUDGE MY VOW",
)
SEED = 167040
TARGET = 136


def interval_windows(positions, copies, size, length):
    """Count starts whose window holds any consecutive subsequence of copies."""
    weight = 0
    rightmost = -1
    for first, last in zip(positions, positions[copies - 1:]):
        lo = max(last - length + 1, rightmost + 1)
        hi = min(first, size - length)
        if lo <= hi:
            weight += hi - lo + 1
            rightmost = hi
    return weight


def by_intervals(texts, length):
    counts = [0] * 83
    for text in texts:
        positions = {symbol: [] for symbol in replay.SYMBOLS}
        for i, symbol in enumerate(text):
            positions[symbol].append(i)
        for symbol, ranks in replay.RANKS.items():
            for copies, rank in enumerate(ranks, 1):
                counts[rank] += interval_windows(positions[symbol], copies, len(text), length)
    return counts


def by_sliding_counts(texts, length):
    counts = [0] * 83
    for text in texts:
        copy_counts = Counter(text[:length])
        active = {}
        for symbol, ranks in replay.RANKS.items():
            for rank in ranks[:copy_counts[symbol]]:
                active[rank] = 0
        last_start = len(text) - length
        for start, (outgoing, incoming) in enumerate(zip(text, text[length:]), 1):
            if incoming == outgoing:
                continue
            removed = copy_counts[outgoing] - 1
            removed_block = replay.RANKS[outgoing]
            if removed < len(removed_block):
                rank = removed_block[removed]
                counts[rank] += start - active.pop(rank)
            copy_counts[outgoing] = removed
            added = copy_counts[incoming]
            added_block = replay.RANKS[incoming]
            if added < len(added_block):
                active[added_block[added]] = start
            copy_counts[incoming] = added + 1
        for rank, start in active.items():
            counts[rank] += last_start + 1 - start
    return counts


def rank_name(rank):
    symbol = replay.CHART[rank]
    return {"rank": rank, "symbol": "space" if symbol == " " else symbol,
            "required_copies": replay.RANKS[symbol].index(rank) + 1}


def availability():
    source = gate.runes()[24:49]
    exposures, window_counts = {}, {}
    for length in solver.LENGTHS:
        counts = by_intervals(source, length)
        assert counts == by_sliding_counts(source, length)
        exposures[length] = counts
        window_counts[length] = sum(len(text) - length + 1 for text in source)
    unavailable = [rank_name(rank) for rank in range(83)
                   if not any(count[rank] for count in exposures.values())]
    gate.seal(gate.RESULT / "source_support.json", {
        "utc": gate.now(), "runes_inclusive": [25, 49], "words_source": gate.pin(gate.BOOK),
        "canonical_lengths": solver.LENGTHS, "window_counts_by_length": window_counts,
        "opportunities_per_rank_by_length": exposures, "unavailable_ranks": unavailable,
        "union_support": 83 - len(unavailable),
    })
    print("Source union support", 83 - len(unavailable), "of 83, unavailable ranks:", unavailable, flush=True)


def full_support_overlay(text, key, rng):
    inserts = [" " + " ".join(order) + " " for order in itertools.permutations(PANGRAMS)]
    assert len({len(insert) for insert in inserts}) == 1
    assert all(all(insert.count(symbol) >= len(block) for symbol, block in replay.RANKS.items())
               for insert in inserts)
    insert_length = len(inserts[0])
    proposals = list(itertools.product(range(len(inserts)), range(len(text) - insert_length + 1)))
    rng.shuffle(proposals)
    for attempt, (variant, offset) in enumerate(proposals, 1):
        overlay = text[:offset] + inserts[variant] + text[offset + insert_length:]
        encrypted = gate.source_encode(overlay, key)
        if gate.no_doubles(encrypted):
            assert set(encrypted) == set(replay.encode(overlay, key)) == set(range(83))
            return overlay, encrypted, {"variant": variant, "offset": offset, "draws": attempt,
                                        "menu": len(proposals), "overlay_length": insert_length}
    return None, None, {"menu": len(proposals), "exhausted": True}


def summarize(truth, ciphertext, identifier, artifact):
    packet = {"id": identifier, "ciphertext": ciphertext}
    output, timing = gate.solve(packet)
    verified = gate.verify_packet(packet, output, artifact)
    exact = output.get("plaintext") == truth
    return {"exact_top_legal": exact, "selected_exact": output["status"] == "selected" and exact,
            "status": output["status"], "score": output.get("score"),
            "legal_plaintexts": verified.get("legal_plaintexts"), "verified": verified["pass"],
            "rank_support": len({rank for body in ciphertext for rank in body}),
            "timing": timing}, output


def stress():
    artifact = gate.load(gate.SCORE)
    packet = gate.load(gate.BULK / "development.json")["case"]
    used = [(row["rune"] - 1, row["start"], row["end"]) for row in packet["source_windows"]]
    windows = gate.Windows(gate.runes(), 20, 23)
    seed_rng = random.Random(SEED)
    key_rng, source_rng, overlay_rng = (random.Random(seed_rng.getrandbits(256)) for _ in range(3))
    target_index = solver.LENGTHS.index(TARGET)
    cases, selections = [], []
    for i, width in enumerate((5,) * 4 + (6,) * 4, 1):
        try:
            plant, ranks = gate.draw_plant(width, windows, used, key_rng, source_rng)
        except RuntimeError as error:
            cases.append({"case": i, "width": width, "construction_failure": str(error)})
            continue
        key, texts = plant["key"], plant["plaintext"]
        report_natural, selected = summarize(texts, ranks, f"natural-support-{i}", artifact)
        modified, encrypted, overlay = full_support_overlay(texts[target_index], key, overlay_rng)
        report_stress = None
        if modified is not None:
            modified_bodies = texts.copy()
            modified_bodies[target_index] = modified
            modified_ranks = ranks.copy()
            modified_ranks[target_index] = encrypted
            report_stress, stressed = summarize(modified_bodies, modified_ranks, f"complete-support-{i}", artifact)
            assert report_stress["rank_support"] == 83
            selections.append(stressed)
        cases.append({
            "case": i, "width": width, "key": key, "source_windows": plant["source_windows"],
            "natural": report_natural, "full_support": report_stress, "overlay": overlay,
        })
        selections.append(selected)
        print(i, "of 8", report_natural["status"], report_stress and report_stress["status"], flush=True)
    natural_good = sum(row.get("natural", {}).get("selected_exact", False) for row in cases)
    stress_good = sum(bool(row.get("full_support") and row["full_support"]["selected_exact"]) for row in cases)
    pin = gate.seal(gate.BULK / "full_support_selections.json", selections)
    gate.seal(gate.RESULT / "full_support_stress.json", {
        "utc": gate.now(), "seed": SEED, "natural_exact_selected": natural_good,
        "full_support_exact_selected": stress_good, "stress_qualified": natural_good >= 6 and stress_good >= 6,
        "cases": cases, "selections": pin,
    })


if __name__ == "__main__":
    {"availability": availability, "stress": stress}[sys.argv[1]]()
