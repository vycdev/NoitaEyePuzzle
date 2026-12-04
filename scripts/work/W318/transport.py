"""Measure what the Manala crib can identify with separate leg alphabets."""
from collections import Counter
from itertools import permutations, product
from math import factorial
import random
from time import perf_counter

from scripts.work.W134.framing import eye_bodies, passages
from scripts.work.W318 import clocks, replay, screen

SEED = 31852214
NULL_SEED = 31852099
DRAWS = 99
ALPHABET = frozenset(range(83))


def set_edge(forward, inverse, left, right):
    if (left in forward and forward[left] != right) or (right in inverse and inverse[right] != left):
        return False
    forward[left], inverse[right] = right, left
    return True


def compatible_count(forward, inverse, forbidden, alphabet_size):
    left, right = forbidden
    if forward.get(left) == right:
        return 0
    free = alphabet_size - len(forward)
    excluded = factorial(free - 1) if left not in forward and right not in inverse else 0
    return factorial(free) - excluded


def source_edges(first, second, shift, assignment):
    a, b = (source[:8] for source in (replay.SOURCES[assignment], replay.SOURCES[1 - assignment]))
    head_a = dict(zip(a, first[shift:shift + 8]))
    head_b = dict(zip(b, second[shift:shift + 8]))
    head_edges = tuple((rank, head_b[token]) for token, rank in head_a.items() if token in head_b)
    exclusive_a, = head_a.keys() - head_b.keys()
    exclusive_b, = head_b.keys() - head_a.keys()
    forbidden = head_a[exclusive_a], head_b[exclusive_b]
    return head_edges, forbidden


def evaluate(first, second, shift, assignment, anchored):
    width = len(first)
    src, dst = first[shift:shift + 16], second[shift:shift + 16]
    if len(set(src)) != 16 or len(set(dst)) != 16:
        return "within_leg", (), 0, None

    forward, inverse = {}, {}
    if anchored:
        flank = [i for i in range(width) if not shift <= i < shift + 16]
        for i in flank:
            if not set_edge(forward, inverse, first[i], second[i]):
                return "flank", (), 0, None

    head, forbidden = source_edges(first, second, shift, assignment)
    for left, right in head:
        if not set_edge(forward, inverse, left, right):
            return "head", (), 0, None
    if forward.get(forbidden[0]) == forbidden[1]:
        return "contrast", (), 0, None

    tails = tuple(zip(src[8:], dst[8:]))
    predictions = tuple((i, forward[left], right) for i, (left, right) in enumerate(tails[:4]) if left in forward)
    for left, right in tails:
        if not set_edge(forward, inverse, left, right):
            return "tail", predictions, 0, None
    count = compatible_count(forward, inverse, forbidden, 83)
    assert count > 0
    return "exact", predictions, len(forward), count


def oracle(first, second, shift, assignment, anchored):
    src, dst = first[shift:shift + 16], second[shift:shift + 16]
    if any(len({seq[i] for i in range(16)}) != 16 for seq in (src, dst)):
        return "within_leg", (), 0, None
    outside = {i for i in range(len(first))} - set(range(shift, shift + 16))
    flank = {(first[i], second[i]) for i in outside} if anchored else set()

    def a_matching(pairs):
        return len(pairs) == len({x for x, _ in pairs}) == len({y for _, y in pairs})

    if not a_matching(flank):
        return "flank", (), 0, None
    labels = [dict(zip(replay.SOURCES[k], seq)) for k, seq in zip((assignment, assignment ^ 1), (src, dst))]
    common = set(labels[0]) & labels[1].keys()
    tail = set(replay.SOURCES[0][8:])
    head = {(labels[0][unit], labels[1][unit]) for unit in common - tail}
    bound = flank | head
    if not a_matching(bound):
        return "head", (), 0, None
    exclusive = tuple(lookup[next(name for name in lookup if name not in common)] for lookup in labels)
    if exclusive in bound:
        return "contrast", (), 0, None
    predictions = tuple((j, r, dst[8 + j]) for j in range(4)
                        for l, r in bound if l == src[8 + j])
    all_pairs = bound | {(labels[0][unit], labels[1][unit]) for unit in tail}
    if not a_matching(all_pairs):
        return "tail", predictions, 0, None
    assert exclusive not in all_pairs
    used_a, used_b = ({pair[index] for pair in all_pairs} for index in range(2))
    n = 83 - len(all_pairs)
    if exclusive[0] not in used_a and exclusive[1] not in used_b:
        count = (n - 1) * factorial(n - 1)
    else:
        count = factorial(n)
    return "exact", predictions, len(all_pairs), count


def verified(first, second, shift, assignment, anchored):
    result = evaluate(first, second, shift, assignment, anchored)
    assert result == oracle(first, second, shift, assignment, anchored)
    return result


def qualifies(result):
    stage, predictions, _, _ = result
    return stage == "exact" and len(predictions) == 4 and all(x == y for _, x, y in predictions)


def small_exhaustion(rng):
    for n in range(2, 7):
        full = tuple(permutations(range(n)))
        for _ in range(48):
            example = rng.choice(full)
            forward = {rank: example[rank] for rank in rng.sample(range(n), rng.randrange(n + 1))}
            inverse = {v: k for k, v in forward.items()}
            left, right = rng.randrange(n), rng.randrange(n)
            count = sum(chart[left] != right and all(chart[k] == v for k, v in forward.items())
                        for chart in full)
            assert count == compatible_count(forward, inverse, (left, right), n)


def synth(rng, trial):
    law = screen.LAWS[trial % 2]
    assignment = trial // 2 % 2
    shift = 4
    starts = 7, 29
    tail = replay.SOURCES[0][8:]
    for _ in range(4096):
        ranks = dict(zip(screen.TOKENS, rng.sample(range(83), 17)))
        transport = rng.sample(range(83), 83)
        a = [ranks[t] for t in replay.SOURCES[assignment]]
        b = [transport[ranks[t]] for t in replay.SOURCES[1 - assignment]]
        flank_before = [ranks[t] for t in tail[:4]]
        filler = rng.sample(sorted(ALPHABET - set(ranks.values())), 7)
        flank_after = [filler[0], ranks[tail[-1]], *filler[1:]]
        base_left = flank_before + a + flank_after
        base_right = [transport[r] for r in flank_before] + b + [transport[r] for r in flank_after]
        # Anchor one of the false aligned head arrows in the first negative.
        head_left, head_right = base_left.copy(), base_right.copy()
        head_left[-1], head_right[-1] = a[0], b[0]
        tail_right = base_right.copy()
        tail_right[shift + 15] = rng.choice(sorted(ALPHABET - set(base_right)))
        all_emissions = [
            tuple((x + start + i) % 83 if law == "minus_index" else x for i, x in enumerate(seq))
            for seq, start in ((base_left, starts[0]), (base_right, starts[1]), (head_left, starts[0]),
                               (head_right, starts[1]), (tail_right, starts[1]))
        ]
        if all(all(x != y for x, y in zip(glyphs, glyphs[1:])) for glyphs in all_emissions):
            break
    else:
        raise RuntimeError("Could not construct a no-double transport plant")
    rows = [normalize(glyphs, law, starts[leg]) for glyphs, leg in zip(all_emissions, (0, 1, 0, 1, 1))]
    assert rows == list(map(tuple, (base_left, base_right, head_left, head_right, tail_right)))
    original = verified(rows[0], rows[1], shift, assignment, True)
    head_edit = verified(rows[2], rows[3], shift, assignment, True)
    tail_edit = verified(rows[0], rows[4], shift, assignment, True)
    assert qualifies(original) and head_edit[0] in ("head", "contrast") and tail_edit[0] == "tail"
    assert len(tail_edit[1]) == 4 and all(x == y for _, x, y in tail_edit[1])
    assert verified(rows[2], rows[3], shift, assignment, False)[0] == "exact"
    assert verified(rows[0], rows[4], shift, assignment, False)[0] == "exact"
    return {"law": law, "assignment": assignment, "positive": original,
            "head_edit": head_edit, "tail_edit": tail_edit}


def normalize(sequence, law, start):
    return tuple((rank - start - i) % 83 if law == "minus_index" else rank
                 for i, rank in enumerate(sequence))


def physical_check(leg, law, normalized, physical):
    panel, start = leg
    for i, value in enumerate(normalized):
        _, digits, raw = physical[panel][start + i]
        assert int(digits, 5) == raw
        assert (value + start + i) % 83 == raw if law == "minus_index" else value == raw


def run_menu(atlas, bodies, check=False, physical=None):
    counts, examples, records = Counter(), [], []
    edges = {law: set() for law in screen.LAWS}
    for row in atlas:
        src, dst = (bodies[panel][start:start + row.width] for panel, start in row.legs)
        assert len(src) == len(dst) == row.width
        assert len(set(src)) == len(set(dst)) == len(set(zip(src, dst)))
        for law in screen.LAWS:
            first, second = (normalize(body, law, start) for body, (_, start) in zip((src, dst), row.legs))
            if physical is not None:
                for leg, normalized in zip(row.legs, (first, second)):
                    physical_check(leg, law, normalized, physical)
            for shift, assignment, anchored in product(range(row.width - 15), (0, 1), (False, True)):
                score = (verified if check else evaluate)(first, second, shift, assignment, anchored)
                stage, predictions, fixed, completions = score
                if check and law == "raw" and anchored and stage != "within_leg":
                    flank = {first[i] for i in range(row.width) if not shift <= i < shift + 16}
                    assert (stage == "exact") == corners_unbound(first, shift, flank)
                is_fit = qualifies(score)
                if anchored and is_fit:
                    edges[law].add(tuple(panel for panel, _ in row.legs))
                groups = ("all", "original") if shift in (0, 4) else ("all",)
                for group in groups:
                    prefix = law, anchored, group
                    counts[(*prefix, "settings")] += 1
                    counts[(*prefix, stage)] += 1
                    if stage == "exact":
                        counts[(*prefix, f"exact_with_{len(predictions)}_forecasts")] += 1
                        if check:
                            records.append((row.identifier, shift, assignment, law, anchored,
                                            len(predictions), fixed, completions))
                    counts[(*prefix, "qualified")] += is_fit
                if physical is not None and is_fit:
                    (pa, sa), (pb, sb) = row.legs
                    forecast_rows = []
                    for offset, predicted, observed in predictions:
                        index_a = sa + shift + 8 + offset
                        index_b = sb + shift + 8 + offset
                        pupils_a, digits_a, rank_a = physical[pa][index_a]
                        pupils_b, digits_b, rank_b = physical[pb][index_b]
                        assert predicted == observed
                        assert (predicted + index_b) % 83 == rank_b if law == "minus_index" else predicted == rank_b
                        forecast_rows.append((replay.SOURCES[0][8 + offset], predicted,
                                              (pa, index_a, pupils_a, digits_a, rank_a),
                                              (pb, index_b, pupils_b, digits_b, rank_b)))
                    examples.append((row.identifier, shift, assignment, law, forecast_rows))
    scores = {law: screen.matched_pairs(set(tuple(sorted(pair)) for pair in pairs))
              for law, pairs in edges.items()}
    for law, pairs in edges.items():
        assert scores[law] == replay.matching(set(tuple(sorted(pair)) for pair in pairs))
    return counts, scores, records, examples


def corners_unbound(window, shift, flank):
    return all(window[i] not in flank for i in (shift, shift + 1))


def count_rows(counts):
    return [[*key, value] for key, value in sorted(counts.items())]


def main():
    start, begin = screen.utc(), perf_counter()
    rng = random.Random(SEED)
    small_exhaustion(rng)
    controls = [synth(rng, trial) for trial in range(16)]
    hashes = {}
    atlas, bodies = passages(hashes), eye_bodies(hashes)
    physical = replay.physical_bodies()
    eye_counts, eye_scores, eye_fits, forecasts = run_menu(atlas, bodies, check=True, physical=physical)
    rng = random.Random(NULL_SEED)
    null_scores = []
    for _ in range(DRAWS):
        counts, scores, _, _ = run_menu(atlas, clocks.relabel(rng, bodies))
        assert {k: v for k, v in counts.items() if k[0] == "raw"} == {
            k: v for k, v in eye_counts.items() if k[0] == "raw"
        }
        null_scores.append(scores)
    tails = {
        law: [1 + sum(scores[law] >= score for scores in null_scores), DRAWS + 1]
        for law, score in eye_scores.items()
    }
    screen.write_receipt("transport.json", {
        "start": start, "end": screen.utc(), "seconds": perf_counter() - begin, "inputs": hashes,
        "seed": SEED, "small_exhaustive_completion_checks": 240, "controls": controls,
        "eye_counts": count_rows(eye_counts), "eye_scores": eye_scores,
        "eye_fits": eye_fits, "four_forecast_attestations": forecasts,
        "null_seed": NULL_SEED, "null_scores": null_scores, "inclusive_tails": tails,
    })
    for law, anchored in product(screen.LAWS, (False, True)):
        prefix = (law, anchored, "all")
        print(law, anchored, {name: eye_counts[(*prefix, name)]
                              for name in ("settings", "exact", "qualified")})
    print(tails)


if __name__ == "__main__":
    main()
