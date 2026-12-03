"""Join alternative marker deletions under a common supplied-letter chart."""

from collections import Counter
import random
from time import perf_counter

from literal_marker import LAWS, encode
import screen


SEEDS = range(828001, 828129)
NODE_CAP = 10_000


def key(seed):
    rng = random.Random(seed ^ 0x82844)
    marker = rng.randrange(83)
    bank = [g for g in range(83) if g != marker]
    names = screen.LETTERS.replace("E", "")
    charts = [dict(zip(names, rng.sample(bank, 25)), E=marker) for _ in range(3)]
    return marker, charts


def map_pairs(text, data, boundary, duration):
    forward = {}
    reverse = {}
    for pos, (letter, glyph) in enumerate(zip(text, data)):
        chart = 2 if boundary <= pos < boundary + duration else pos % 2
        row, value = (chart, letter), (chart, glyph)
        if forward.get(row, glyph) != glyph or reverse.get(value, letter) != letter:
            return None
        forward[row] = glyph
        reverse[value] = letter
    return forward, reverse


def printed_pairs(text, printed, boundary, duration):
    end = min(boundary + duration, 40)
    changed = frozenset((2, x, y) for x, y in zip(text[boundary:end], printed[boundary + 1:end + 1]))
    relation = changed
    for chart in (0, 1):
        initial = zip(text[chart:boundary:2], printed[chart:boundary:2])
        restart = end + ((chart - end) % 2)
        tail = zip(text[restart::2], printed[restart + 1::2])
        relation |= frozenset((chart, letter, glyph) for group in (initial, tail) for letter, glyph in group)
    return relation if consistent(relation) else None


def consistent(relation):
    return (len(relation) == len({(chart, letter) for chart, letter, _ in relation})
            == len({(chart, glyph) for chart, _, glyph in relation}))


def alternatives(records, marker, duration, work):
    maps, relations = [], []
    for text, printed in records:
        row, alternative = [], []
        for boundary in screen.BOUNDARIES:
            if printed[boundary] != marker:
                continue
            data = printed[:boundary] + printed[boundary + 1:]
            candidate = map_pairs(text, data, boundary, duration)
            relation = printed_pairs(text, printed, boundary, duration)
            assert (candidate is None) == (relation is None)
            if candidate is not None:
                assert relation == frozenset((slot, c, g) for (slot, c), g in candidate[0].items())
                row.append(candidate)
                alternative.append(relation)
            work["local_removal_checks"] += 1
        if not row:
            return (), ()
        maps.append(row)
        relations.append(alternative)
    return maps, relations


def joins(maps):
    ordered = sorted(maps, key=len)
    out = set()
    nodes = 0

    def descent(index, forward, reverse):
        nonlocal nodes
        if index == len(ordered):
            out.add(frozenset((chart, letter, glyph) for (chart, letter), glyph in forward.items()))
            return
        for left, right in ordered[index]:
            nodes += 1
            if nodes > NODE_CAP:
                return
            if all(forward.get(k, v) == v for k, v in left.items()) and all(reverse.get(k, v) == v for k, v in right.items()):
                descent(index + 1, forward | left, reverse | right)
                if nodes > NODE_CAP:
                    return

    descent(0, {}, {})
    return out, nodes


def independent_joins(relations):
    joined = {frozenset()}
    nodes = 0
    for row in reversed(relations):
        next_layer = set()
        for current in joined:
            for candidate in row:
                nodes += 1
                if nodes > NODE_CAP:
                    return set(), nodes
                match = current | candidate
                if consistent(match):
                    next_layer.add(match)
        joined = next_layer
        if not joined:
            break
    return joined, nodes


def fit(records, work):
    possible = set.intersection(*({printed[b] for b in screen.BOUNDARIES} for _, printed in records))
    independent = set(range(83))
    for _, printed in records:
        independent.intersection_update(glyph for pos, glyph in enumerate(printed) if 8 <= pos <= 30 and pos % 2 == 0)
    assert possible == independent
    work["label_duration_menu"] += 83 * len(LAWS)
    work["placement_prefilter_rejections"] += (83 - len(possible)) * len(LAWS)
    fits = {}
    caps = 0
    for marker in sorted(possible):
        for law, duration in LAWS.items():
            maps, relations = alternatives(records, marker, duration, work)
            if not maps:
                continue
            primary, first_nodes = joins(maps)
            verifier, second_nodes = independent_joins(relations)
            work.update({"forward_nodes": first_nodes, "reverse_nodes": second_nodes})
            if max(first_nodes, second_nodes) > NODE_CAP:
                caps += 1
                continue
            assert primary == verifier
            work["fully_joined_candidate_checks"] += 1
            if primary:
                fits[(marker, law)] = primary
    return fits, caps


def replay_test(text, skeleton, marker, duration, worlds, work):
    primary = set()
    independent = set()
    for boundary in screen.BOUNDARIES:
        if skeleton[boundary] != marker:
            continue
        aligned = skeleton[:boundary] + skeleton[boundary + 1:]
        for relation in worlds:
            lookup = {(slot, letter): glyph for slot, letter, glyph in relation}
            prediction = tuple(
                lookup.get((2 if boundary <= pos < boundary + duration else pos % 2, letter))
                for pos, letter in enumerate(text)
            )
            if all(p is None or (p == marker) == (q == marker) for p, q in zip(prediction, aligned)):
                primary.add((boundary, prediction[boundary:boundary + 5]))

            # Independent replay stays in physical coordinates, with three separate charts.
            tables = [{letter: label for slot, letter, label in relation if slot == i} for i in range(3)]
            ordinary = [tables[i % 2].get(c) for i, c in enumerate(text)]
            stop = min(40, boundary + duration)
            variant = ordinary[:boundary] + [marker] + [tables[2].get(c) for c in text[boundary:stop]] + ordinary[stop:]
            must_mark = {i for i, glyph in enumerate(variant) if glyph == marker}
            observed = {i for i, glyph in enumerate(skeleton) if glyph == marker}
            must_omit = {i for i, glyph in enumerate(variant) if glyph is not None and glyph != marker}
            if must_mark <= observed and must_omit.isdisjoint(observed):
                independent.add((boundary, tuple(variant[boundary + 1:boundary + 6])))
            work["test_alignment_paths"] += 1
    assert primary == independent
    return primary


def known_cipher(text, charts, marker, boundary, duration):
    first = [charts[pos % 2][c] for pos, c in enumerate(text[:boundary])]
    stop = min(40, boundary + duration)
    changed = [charts[2][c] for c in text[boundary:stop]]
    tail = [charts[pos % 2][text[pos]] for pos in range(stop, 40)]
    return first + [marker] + changed + tail


def counterexample():
    marker, charts = key(SEEDS.start)
    text = "A" * 8 + "E" * 6 + "B" * 26
    receipt = {}
    for law, duration in LAWS.items():
        a = encode(text, charts, marker, 8, duration)
        b = known_cipher(text, charts, marker, 10, duration)
        assert a == b
        for boundary in (8, 10):
            assert all(i == marker for i in a[8:15])
            assert map_pairs(text, a[:boundary] + a[boundary + 1:], boundary, duration) is not None
        receipt[law] = {"physical_glyphs": a, "legal_distinct_insertion_positions": [8, 10]}
    return {"marker": marker, "plaintext": text, "laws": receipt}


def run():
    started = perf_counter()
    source = screen.verse()
    work = Counter()
    totals = {law: Counter() for law in LAWS}
    toy = counterexample()
    for seed in SEEDS:
        marker, charts = key(seed)
        _, recipes = screen.draw(source, seed, 30)
        texts = [source[r["start"]:r["start"] + 40] for r in recipes]
        for planted, duration in LAWS.items():
            rows = []
            for text, recipe in zip(texts, recipes):
                boundary = recipe["boundary"]
                encrypted = encode(text, charts, marker, boundary, duration)
                assert encrypted == known_cipher(text, charts, marker, boundary, duration)
                rows.append((text, encrypted))
                work["physical_glyphs"] += len(encrypted)
            fits, caps = fit(rows[6:], work)
            work["capped_candidates"] += caps
            count = totals[planted]
            count["training_unique_settings"] += len(fits) == 1 and not caps
            count["training_true_setting_survives"] += (marker, planted) in fits
            count["training_unresolved_packets"] += caps > 0
            count["training_alternate_partial_maps"] += max(0, len(fits.get((marker, planted), ())) - 1)
            if caps or len(fits) != 1:
                continue
            (guess, name), worlds = next(iter(fits.items()))
            assert (guess, name) == (marker, planted)
            hits = 0
            for (text, encrypted), recipe in zip(rows[:6], recipes):
                boundary = recipe["boundary"]
                skeleton = [guess if g == guess else None for g in encrypted]
                paths = replay_test(text, skeleton, guess, LAWS[name], worlds, work)
                if not paths or len({b for b, _ in paths}) != 1:
                    count["test_ambiguous_or_empty_insertion"] += 1
                elif len(paths) != 1 or None in next(iter(paths))[1]:
                    count["test_uncovered_prediction"] += 1
                else:
                    good = paths == {(boundary, tuple(encrypted[boundary + 1:boundary + 6]))}
                    count["test_wrong_complete"] += not good
                    hits += good
            count["test_exact_windows"] += hits
            count["four_cell_qualification"] += name == "four" and hits >= 4
    outcomes = {law: tally["four_cell_qualification"] for law, tally in totals.items()}
    qualified = outcomes["four"] >= 96 and all(outcomes[law] <= 16 for law in LAWS if law != "four")
    screen.write(screen.RESULTS / "ambiguous_marker.json", {
        "qualifying": outcomes, "qualified": qualified, "totals": totals, "work_replayed": work,
        "finite_ambiguity_control": toy, "node_cap_per_candidate_per_join": NODE_CAP,
        "seeds": [SEEDS.start, SEEDS.stop - 1], "runtime_seconds": round(perf_counter() - started, 6),
        "recipe": "python3 -B scripts/work/W082/ambiguous_marker.py",
    })
    print({"qualifying": outcomes, "qualified": qualified, "work_replayed": dict(work)})


if __name__ == "__main__":
    run()
