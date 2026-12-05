"""Exact and constructive ambiguity counts for cuts with the expansion oracle supplied."""

from collections import Counter, defaultdict
from itertools import accumulate, combinations
import json
from time import perf_counter

from audit import seeded, source
from power import BULK, hash_file, protocol_hash, read


OUT = BULK.parents[1] / "results/work/W409"
HEADER = "### Follow-up 5 — Count possible cuts with the true expansion map supplied"


def site_inventory(expansions):
    return [{pair: tag for tag, pair in expansions.items() if tag[0] == side} for side in "PS"]


def named_segments(tape, expansions, limit):
    inventory = site_inventory(expansions)
    cells = [[] for _ in range(len(tape) + 1)]
    for start in range(len(tape)):
        raw = ""
        marked = False
        for index in range(start, min(start + limit, len(tape))):
            tag = tape[index]
            if tag in expansions and tag[0] == "P" and index != start:
                break
            raw += expansions.get(tag, tag)
            if len(raw) > limit:
                break
            marked |= tag in expansions
            if len(raw) >= 5 or not marked:
                eligible = len(raw) >= 5 and (int(raw[:2] in inventory[0]) + int(raw[-2:] in inventory[1]))
                cells[start].append((index + 1, int(eligible), len(raw)))
            if tag in expansions and tag[0] == "S":
                break
    return cells


def accumulate_paths(segments, width, nwords, ceiling, reverse=False):
    states = [defaultdict(int) for _ in range(width + 1)]
    if reverse:
        starts = range(width - 1, -1, -1)
        states[width][0, 0] = 1
    else:
        starts = range(width)
        states[0][0, 0] = 1
    for start in starts:
        for end, eligible, _ in segments[start]:
            old = states[end if reverse else start]
            new = states[start if reverse else end]
            for (words, count), ways in old.items():
                if words < nwords and count + eligible <= ceiling:
                    new[words + 1, count + eligible] += ways
    return states


def path_census(segments, width, nwords, targets, cuts):
    forward = accumulate_paths(segments, width, nwords, max(targets))
    backward = accumulate_paths(segments, width, nwords, max(targets), reverse=True)
    total = sum(forward[width].get((nwords, marks), 0) for marks in targets)
    assert total == sum(backward[0].get((nwords, marks), 0) for marks in targets)
    through = [sum(count * backward[cut].get((nwords - prior_words, target - prior_marks), 0)
                   for (prior_words, prior_marks), count in forward[cut].items()
                   for target in targets) for cut in cuts]
    return total, through, backward


def unrank(segments, backward, nwords, targets, index):
    start, passed = 0, 0
    cuts = []
    for remaining in reversed(range(nwords)):
        for end, n, _ in segments[start]:
            count = sum(backward[end].get((remaining, target - passed - n), 0) for target in targets)
            if index < count:
                cuts.append(end)
                start = end
                passed += n
                break
            index -= count
        else:
            raise AssertionError("partition rank out of range")
    assert cuts[-1] == len(segments) - 1 and passed in targets and index == 0
    return cuts


def role_offsets(tape, expansions, limit):
    # Rebuild the graph without using the chronological expansion of candidate spans.
    raw_parts = [expansions.get(symbol, symbol) for symbol in tape]
    raw = "".join(raw_parts)
    offsets = [0, *accumulate(map(len, raw_parts))]
    prefix_positions = {i for i, symbol in enumerate(tape) if symbol.startswith("P") and symbol in expansions}
    suffix_positions = {i for i, symbol in enumerate(tape) if symbol.startswith("S") and symbol in expansions}
    any_marks = prefix_positions | suffix_positions
    prefix_sums = [0, *accumulate(i in any_marks for i in range(len(tape)))]
    inventory = site_inventory(expansions)
    arcs = [[] for _ in offsets]
    for hi in range(1, len(offsets)):
        for lo in range(max(0, hi - limit), hi):
            expanded = offsets[hi] - offsets[lo]
            marks = prefix_sums[hi] - prefix_sums[lo]
            if expanded > limit or (expanded < 5 and marks):
                continue
            if marks != int(lo in prefix_positions) + int(hi - 1 in suffix_positions):
                continue
            fragment = raw[offsets[lo]:offsets[hi]]
            count = sum(fragment[a:b] in inv for a, b, inv in ((0, 2, inventory[0]), (-2, None, inventory[1])))
            arcs[lo].append((hi, count * (expanded >= 5), expanded))
    return arcs, raw, offsets


def packed_layers(arcs, nwords, maximum, reverse=False):
    width = len(arcs) - 1
    digit = width  # At most 2^(width-1) partitions for any fixed start/end/body width.
    pad = (1 << ((maximum + 1) * digit)) - 1
    initial = [0] * (width + 1)
    initial[width if reverse else 0] = 1
    layers = [initial]
    transitions = [(high, low, count * digit) if reverse else (low, high, count * digit)
                   for low in range(width) for high, count, _ in arcs[low]]
    for _ in range(nwords):
        prev = layers[-1]
        new = [0] * (width + 1)
        for before, after, offset in transitions:
            new[after] += (prev[before] << offset) & pad
        layers.append(new)
    return layers


def packed_counts(arcs, nwords, targets, cuts):
    left = packed_layers(arcs, nwords, max(targets))
    right = packed_layers(arcs, nwords, max(targets), reverse=True)
    digit = len(arcs) - 1
    mask = (1 << digit) - 1

    def extract(polynomial):
        return sum((polynomial >> (target * digit)) & mask for target in targets)

    total = extract(left[-1][-1])
    assert total == extract(right[-1][0])
    return total, [extract(sum(left[i][cut] * right[nwords - i][cut] for i in range(1, nwords))) for cut in cuts]


def reencode(tape, cuts, expanded, offsets, expansions, limit, targets):
    result, raw_lengths = [], []
    subtotal = 0
    banks = site_inventory(expansions)
    assert cuts and cuts[-1] == len(tape) and all(0 <= x < y for x, y in zip([0] + cuts, cuts))
    for lo, hi in zip([0] + cuts[:-1], cuts):
        word = expanded[offsets[lo]:offsets[hi]]
        raw_lengths.append(len(word))
        assert 1 <= len(word) <= limit
        built = list(word)
        if len(word) >= 5:
            possible = [banks[0].get(word[:2]), banks[1].get(word[-2:])]
            subtotal += sum(tag is not None for tag in possible)
            if tape[hi - 1] == possible[1]:
                built[-2:] = [possible[1]]
            if tape[lo] == possible[0]:
                built[:2] = [possible[0]]
        result.extend(built)
    assert result == tape and subtotal in targets
    return raw_lengths, subtotal


def candidates_for_swaps(graph, cuts, raw, offsets, vocabulary):
    marks_and_lengths = [{end: (eligibility, width) for end, eligibility, width in edges} for edges in graph]
    available, lexical = {}, {}
    borders = [0] + cuts
    for index, (lo, old, hi) in enumerate(zip(borders, borders[1:], borders[2:])):
        new = lo + hi - old
        if old == new or new not in marks_and_lengths[lo] or hi not in marks_and_lengths[new]:
            continue
        old_pair = [marks_and_lengths[lo][old], marks_and_lengths[old][hi]]
        new_pair = [marks_and_lengths[lo][new], marks_and_lengths[new][hi]]
        if sum(count for count, _ in old_pair) != sum(count for count, _ in new_pair):
            continue
        if sorted(width for _, width in old_pair) != sorted(width for _, width in new_pair):
            continue
        available[index] = new
        if raw[offsets[lo]:offsets[new]] in vocabulary and raw[offsets[new]:offsets[hi]] in vocabulary:
            lexical[index] = new
    return available, lexical


def maximal_swaps(candidates, words):
    chosen = {}
    for i, target in sorted(candidates.items()):
        if i - 1 not in chosen:
            chosen[i] = target
    optimal = [0] * (words + 1)
    for end in range(2, words + 1):
        optimal[end] = max(optimal[end - 1], optimal[end - 2] + (end - 2 in candidates))
    assert len(chosen) == optimal[-1]
    return chosen


def construct_swaps(tape, original, graph, raw, offsets, vocabulary, limit, targets, original_raw, eligibility,
                    expansions):
    choices, lexical = candidates_for_swaps(graph, original, raw, offsets, vocabulary)
    ordinary_widths = sorted(b - a for a, b in zip([0] + original[:-1], original))
    chosen = maximal_swaps(choices, len(original))
    witnesses = [{index: value} for index, value in choices.items()] + [chosen]
    for witness in witnesses:
        alternate = [witness.get(i, boundary) for i, boundary in enumerate(original)]
        widths, subtotal = reencode(tape, alternate, raw, offsets, expansions, limit, targets)
        assert sorted(widths) == sorted(original_raw) and subtotal == eligibility
        assert sorted(b - a for a, b in zip([0] + alternate[:-1], alternate)) == ordinary_widths
    return {"candidate_swaps": len(choices), "disjoint_swaps": len(chosen), "lexical_swaps": len(lexical),
            "disjoint_lexical_swaps": len(maximal_swaps(lexical, len(original))), "swap_witness": list(chosen.items())}


def tiny_fixtures():
    draw = seeded("geometry", "tiny")
    expansions = {"P0": "AB", "S0": "BA"}
    cases = 0
    partitions = 0
    kinds = Counter()
    for index in range(96):
        nwords = (2, 3, 4)[index % 3]
        if index < 32:
            words = [["P0", *draw.choices("ABC", k=2), "C"],
                     *[["C"] for _ in range(nwords - 2)], list("ACABA")]
            tape = [item for word in words for item in word]
            limit = 5
        elif index < 64:
            tape = draw.choices(("A", "B", "C", "P0", "S0"), weights=(5, 5, 5, 1, 1), k=draw.randrange(7, 14))
            limit = draw.randrange(4, 8)
        else:
            tape = ["S0", *draw.choices("ABC", k=draw.randrange(5, 12))]
            limit = draw.randrange(4, 8)
        marks = sum(tag in expansions for tag in tape)
        targets = (2 * marks - 1, 2 * marks) if marks else (0,)
        graph = named_segments(tape, expansions, limit)
        secondary, raw, offsets = role_offsets(tape, expansions, limit)
        assert graph == secondary
        possibilities = []
        for inside in combinations(range(1, len(tape)), nwords - 1):
            cuts = [*inside, len(tape)]
            partitions += 1
            try:
                reencode(tape, cuts, raw, offsets, expansions, limit, targets)
            except AssertionError:
                continue
            possibilities.append(cuts)
        evaluated_positions = list(range(1, len(tape)))
        expected = [sum(position in cuts for cuts in possibilities) for position in evaluated_positions]
        count, support, backward = path_census(graph, len(tape), nwords, targets, evaluated_positions)
        assert count == len(possibilities) and support == expected
        assert packed_counts(secondary, nwords, targets, evaluated_positions) == (count, support)
        for rank, actual in enumerate(possibilities):
            assert unrank(graph, backward, nwords, targets, rank) == actual
        if index < 32:
            assert count >= 1
        elif index >= 64:
            assert count == 0
        kinds["impossible" if count == 0 else "unique" if count == 1 else "ambiguous"] += 1
        cases += 1
    assert kinds["ambiguous"] and kinds["impossible"]
    return {"tiny_cases": cases, "tiny_partitions_examined": partitions, "tiny_outcomes": kinds}


def main():
    begin = perf_counter()
    freeze = protocol_hash(HEADER)
    fixtures = tiny_fixtures()
    primary, views = read("primary_answers"), read("primary_views")
    lookup = {tuple(keys): name for name, keys in primary["lookup"].items()}
    report = []
    for edition, record in primary["editions"].items():
        words, pin = source(edition)
        assert pin == record["sha256"]
        vocabulary = {word for runo in range(1, 17) for word in words[runo]}
        expansion = {f"{letter}{rank}": pair for letter, units in zip("PS", record["inventory"])
                     for rank, (pair, _) in enumerate(units)}
        for packet, truth in enumerate(record["packets"]):
            inverse = {label: tag for tag, label in truth["naming"].items()}
            view = views[lookup[edition, packet, 50, "edge"]]
            for body, ((tokens, cuts), (runo, lo, _), source_body) in enumerate(zip(view, truth["roots"], truth["doses"]["50"])):
                tape = [inverse[token] for token in tokens]
                nwords = source_body["words"]
                observed = words[runo][lo:lo + nwords]
                limit = max(map(len, observed))
                k = sum(tag in expansion for tag in tape)
                targets = (2 * k - 1, 2 * k) if k else (0,)
                assert k == len(source_body["edge"]) and len(cuts) == nwords
                graph = named_segments(tape, expansion, limit)
                alt_graph, raw, offsets = role_offsets(tape, expansion, limit)
                assert graph == alt_graph and raw == "".join(observed)
                count, support, backward = path_census(graph, len(tape), nwords, targets, cuts[:-1])
                assert (count, support) == packed_counts(alt_graph, nwords, targets, cuts[:-1])
                actual_lengths, actual_eligible = reencode(tape, cuts, raw, offsets, expansion, limit, targets)
                assert actual_lengths == list(map(len, observed)) and actual_eligible == source_body["eligible"]
                assert count >= 1 and all(1 <= support_count <= count for support_count in support)
                witness = None
                if count > 1:
                    witness = unrank(graph, backward, nwords, targets, 0)
                    if witness == cuts:
                        witness = unrank(graph, backward, nwords, targets, 1)
                    assert witness != cuts
                    reencode(tape, witness, raw, offsets, expansion, limit, targets)
                swaps = construct_swaps(tape, cuts, graph, raw, offsets, vocabulary, limit, targets,
                                        actual_lengths, actual_eligible, expansion)
                assert count >= 2 ** swaps["disjoint_swaps"]
                report.append({"edition": edition, "packet": packet, "body": body, "word_count": nwords, "marks": k,
                               "legal": count, "forced_actual_cuts": sum(n == count for n in support),
                               "alt_cuts": witness, **swaps})
    result = {"protocol_sha256": freeze, "primary_view_sha256": hash_file(BULK / "primary_views.json"),
              "primary_answers_sha256": hash_file(BULK / "primary_answers.json"), "replayed": len(report),
              "tiny": fixtures, "runtime_seconds": perf_counter() - begin, "bodies": report}
    (OUT / "geometry.json").write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print(fixtures, f"replayed {len(report)} bodies in {result['runtime_seconds']:.2f} seconds")


if __name__ == "__main__":
    main()
