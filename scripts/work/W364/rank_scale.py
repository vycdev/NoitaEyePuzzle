"""Screen the repeated-word invariant under independent word rank scales."""

import json
import random
from collections import Counter, defaultdict
from time import perf_counter

from layout_distance import CELLS, LAYOUTS, SLAB, independent_words
from placement import PROTECTED, disjoint_starts, filler, interval_dp, residues
from placement import shared_offsets_witness
from replay import SLOTS, physical_bodies
from screen import CAP, LENGTHS, MARKER, MODULUS, NULL_COUNT, ORDER, OUT, ROUNDS
from screen import SEED, TARGET, WIDTH, no_doubles, read_eye_bodies, suffix_shuffle
from work.W306.sampling import euler_reorder


INVERSES = {n: pow(n, -1, MODULUS) for n in range(1, MODULUS)}


def direction(pair):
    a, b = pair
    return (1, b * INVERSES[a] % MODULUS) if a else (0, int(b != 0))


def proportional(left, right):
    if left == (0, 0) or right == (0, 0):
        return left == right
    e1, d1 = left
    e2, d2 = right
    return (e1 * d2 - e2 * d1) % MODULUS == 0


def gapped(body):
    groups = defaultdict(list)
    for start in range(1, len(body) - WIDTH + 1):
        groups[direction(residues(body[start:start + WIDTH]))].append(start)
    return max(map(disjoint_starts, groups.values()), key=len)


def slotted(body):
    best = None
    peak = 0
    for start in range(1, len(body) - SLAB + 1):
        # E = slots 1 and 6, D = slots 2 and 7, stored slot-major.
        directions = [direction(((body[start + 42 + r] - body[start + 7 + r]) % MODULUS,
                                 (body[start + 49 + r] - body[start + 14 + r]) % MODULUS))
                      for r in range(ROUNDS)]
        counts = Counter(directions)
        key, support = counts.most_common(1)[0]
        if support > peak:
            best = {"start": start, "rounds": [r for r, d in enumerate(directions) if d == key]}
            peak = support
            if peak == ROUNDS:
                break
    return best


def score(packet):
    gapped_hits = [gapped(body) for body in packet]
    slotted_hits = [slotted(body) for body in packet]
    qualifiers = [sum(len(hit) == ROUNDS for hit in gapped_hits),
                  sum(len(hit["rounds"]) == ROUNDS for hit in slotted_hits)]
    return qualifiers, gapped_hits, slotted_hits


def certify(words):
    scaled = []
    for word in words:
        e, d = residues(word)
        multiplier = INVERSES.get(e or d, 1)
        scaled.append(tuple(rank * multiplier % MODULUS for rank in word))
    shared_offsets_witness(scaled)


def verify_eye(packet, gapped_hits, slotted_hits):
    slab_count = 0
    word_count = 0
    for body, gapped_hit, slotted_hit in zip(packet, gapped_hits, slotted_hits):
        groups = {}
        for start in range(1, len(body) - WIDTH + 1):
            step = residues(body[start:start + WIDTH])
            representative = next((r for r in groups if proportional(step, r)), step)
            groups.setdefault(representative, []).append(start)
            word_count += 1
        assert len(gapped_hit) == max(interval_dp(group)[0] for group in groups.values())
        certify([body[start:start + WIDTH] for start in gapped_hit])

        optimum = 0
        for start in range(1, len(body) - SLAB + 1):
            words = independent_words(body[start:start + SLAB], "slot_major")
            differences = list(map(residues, words))
            counts = [sum(proportional(a, b) for b in differences) for a in differences]
            optimum = max(optimum, max(counts))
            slab_count += 1
            if start == slotted_hit["start"]:
                certify([words[r] for r in slotted_hit["rounds"]])
        assert len(slotted_hit["rounds"]) == optimum
    return {"gapped_words": word_count, "slot_major_slabs": slab_count}


def plant_panel(length, layout, rng):
    for draw in range(1, CAP + 1):
        start = rng.randrange(1, length - SLAB + 1)
        offsets = [rng.randrange(MODULUS) for _ in range(WIDTH)]
        if residues(offsets)[0] == 0:
            continue
        slab = [None] * SLAB
        scales = rng.sample(range(1, MODULUS), ROUNDS)
        for scale, cells in zip(scales, CELLS[layout]):
            chart = rng.sample(range(MODULUS), 6)
            for slot, i in enumerate(cells):
                slab[i] = scale * (chart[SLOTS[slot]] + offsets[slot]) % MODULUS
        body = [MARKER, *filler(start - 1, rng, MARKER), *slab,
                *filler(length - start - SLAB, rng, slab[-1])]
        if not no_doubles(body):
            continue
        last_word = CELLS[layout][-1]
        final = start + last_word[7]
        for slot in (0, 3, 4, 5):
            other = start + last_word[slot]
            if body[final] == body[other]:
                continue
            broken = body.copy()
            broken[final], broken[other] = broken[other], broken[final]
            if no_doubles(broken):
                assert Counter(body) == Counter(broken)
                return body, broken, start, draw
    raise RuntimeError("Independent-scale carrier draw cap")


def at_anchor(body, layout, start):
    words = independent_words(body[start:start + SLAB], layout)
    differences = list(map(residues, words))
    fits = len(set(map(direction, differences))) == 1
    assert fits == all(proportional(differences[0], step) for step in differences)
    if fits:
        certify(words)
    return fits


def controls():
    rng = random.Random(SEED + 400)
    records = []
    for layout in LAYOUTS:
        for _ in range(12):
            exact, wrong, starts, draws = zip(*(plant_panel(n, layout, rng) for n in LENGTHS))
            counts = [sum(at_anchor(body, layout, start) for body, start in zip(packet, starts))
                      for packet in (exact, wrong)]
            records.append({
                "layout": layout, "draws": draws, "known_starts": starts,
                "anchored_positive": counts[0], "anchored_negative": counts[1],
                "unanchored_positive": score(exact)[0], "unanchored_negative": score(wrong)[0],
            })
    return records


def null_scores(bodies, kind, rows):
    results = []
    for row in rows:
        seed = row["seed"]
        if kind == "histogram":
            packet, _ = suffix_shuffle(bodies, seed)
        else:
            rng = random.Random(seed)
            packet = [euler_reorder(body, rng, protected=PROTECTED - 1) for body in bodies]
        moved = sum(a != b for body, original in zip(packet, bodies)
                    for a, b in zip(body, original))
        assert moved == row["changed_cells"]
        results.append({"seed": seed, "calls": score(packet)[0]})
    return results


def main():
    t0 = perf_counter()
    control_records = controls()
    anchor_calls = {
        layout: [sum(r[key] >= TARGET for r in control_records if r["layout"] == layout)
                 for key in ("anchored_positive", "anchored_negative")]
        for layout in LAYOUTS
    }
    controls_time = perf_counter() - t0
    bodies = physical_bodies()
    assert bodies == read_eye_bodies()
    receipt = json.loads((OUT / "placement.json").read_text(encoding="utf-8"))
    assert all(len(rows) == NULL_COUNT for rows in receipt["nulls"].values())
    t1 = perf_counter()
    calls, gapped_hit, slotted_hit = score(bodies)
    checked = verify_eye(bodies, gapped_hit, slotted_hit)
    nulls = {kind: null_scores(bodies, kind, rows) for kind, rows in receipt["nulls"].items()}
    tails = {kind: 1 + sum(max(row["calls"]) >= max(calls) for row in rows)
             for kind, rows in nulls.items()}
    if any(positive < 10 or negative > 1 for positive, negative in anchor_calls.values()):
        verdict = "UNCLEAR"
    elif max(calls) < TARGET:
        verdict = "NOTHING"
    else:
        verdict = "SIGNAL" if max(tails.values()) / (NULL_COUNT + 1) <= .05 else "UNCLEAR"
    result = {
        "order": ORDER, "layouts": LAYOUTS, "controls": control_records, "anchor_calls": anchor_calls,
        "controls_seconds": controls_time, "eye_calls": calls, "eye_gapped_hits": gapped_hit,
        "eye_slotted_hits": slotted_hit, "replay": checked, "nulls": nulls,
        "tail_count_inclusive": tails, "eye_and_null_seconds": perf_counter() - t1,
        "verdict": verdict,
    }
    (OUT / "rank_scale.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print({"eye_calls": calls, "tail_count_inclusive": tails, "verdict": verdict})


if __name__ == "__main__":
    main()
