"""Plant literal flanks in synthetic panels with the actual labeled margins."""

import itertools
import json
import random
import signal
import time
from collections import Counter

from controls import replay_packet
from followups import no_doubles
from registered_scan import timeout
from replay import audit_corpus, audit_geometry, audit_score
from screen import (OPENING, Core, build_geometry, coordinates, ensure_core_patterns,
                    equality_pattern, literal_hits, load_csv, sample_labels, score, write_receipt)


LENGTHS = (12, 16, 20, 25, 30, 33)
PAIR_CAP = 100
FILL_CAP = 400
NULL_COUNT = 399


def residual(body):
    return Counter(body) - Counter(body[:OPENING])


def exact_fill(body, fixed, rng):
    left = Counter(body)
    cells = dict(enumerate(body[:OPENING]))
    assert not (set(cells) & set(fixed))
    cells.update(fixed)
    for value in cells.values():
        left[value] -= 1
    assert min(left.values()) >= 0
    positions = [pos for pos in range(len(body)) if pos not in cells]
    symbols = [value for value in sorted(left) for _ in range(left[value])]
    assert len(positions) == len(symbols)
    row = list(body)
    for pos, value in cells.items():
        row[pos] = value
    for step in range(1, FILL_CAP + 1):
        rng.shuffle(symbols)
        for pos, value in zip(positions, symbols):
            row[pos] = value
        if no_doubles(row):
            assert Counter(row) == Counter(body)
            return tuple(row), step
    return None, FILL_CAP


def draw_core_shape(width, repeats, rng):
    symbols = [*range(width - repeats), *range(repeats)]
    for _ in range(FILL_CAP):
        rng.shuffle(symbols)
        if no_doubles(symbols):
            return symbols
    return None


def donor_chart(word, body, rng):
    counts = Counter(body)
    fixed = set(body[:OPENING]) | set(word)
    chart = {}
    for glyph in word:
        partners = sorted(label for label, count in counts.items() if count == counts[glyph] and label not in fixed)
        if not partners:
            return None
        partner = rng.choice(partners)
        fixed.add(partner)
        chart[glyph], chart[partner] = partner, glyph
    return chart


def name_symbols(shape, stock, excluded, supplied, rng):
    counts = Counter(shape)
    names = dict(supplied)
    reserved = set(excluded) | set(supplied.values())
    for symbol in sorted(counts, key=lambda x: (-counts[x], x)):
        if symbol in supplied:
            assert stock[supplied[symbol]] >= counts[symbol]
            continue
        choices = sorted(label for label, count in stock.items() if count >= counts[symbol] and label not in reserved)
        if not choices:
            return None
        selected = rng.choice(choices)
        names[symbol] = selected
        reserved.add(selected)
    return tuple(names[symbol] for symbol in shape)


def pair_layout(bodies, case, pair, a, b, rng):
    left, right = bodies[a], bodies[b]
    width = LENGTHS[(case + 2 * pair) % len(LENGTHS)]
    size = 2 + (case + pair) % 4
    repeats = 2 + (case + 2 * pair) % 4
    displacement = 1 if (case + pair) % 2 == 0 else -1
    on_left = (case // 2 + pair) % 2 == 0
    first = rng.randint(32 - min(0, displacement), min(len(left), len(right) - displacement) - width - 8)
    second = first + displacement
    side_start = first - size if on_left else first + width
    other_side = side_start + displacement
    spare_a, spare_b = residual(left), residual(right)
    alphabet = sorted((set(spare_a) & set(spare_b)) - set(right[:OPENING]))
    anchor_choices = [glyph for glyph in alphabet if spare_a[glyph] >= 2]
    if len(alphabet) < size or not anchor_choices:
        return None
    for assignment in range(1, PAIR_CAP + 1):
        first_outward = rng.choice(anchor_choices)
        extras = rng.sample([g for g in alphabet if g != first_outward], size - 1)
        word = [*extras, first_outward] if on_left else [first_outward, *extras]
        chart = donor_chart(word, right, rng)
        shape = draw_core_shape(width, repeats, rng)
        if chart is None or shape is None:
            continue
        closest = shape[0 if on_left else -1]
        singletons = sorted({symbol for symbol in shape if symbol >= repeats} - {closest})
        with_anchor = rng.choice(singletons)
        core_left = name_symbols(shape, spare_a - Counter(word), word, {with_anchor: first_outward}, rng)
        core_right = name_symbols(shape, spare_b - Counter(word), word, {}, rng)
        if core_left is None or core_right is None:
            continue
        fixed_a = dict(itertools.chain(enumerate(word, side_start), enumerate(core_left, first)))
        fixed_b = dict(itertools.chain(enumerate(word, other_side), enumerate(core_right, second)))
        filled_a, fills_a = exact_fill(left, fixed_a, rng)
        filled_b, fills_b = exact_fill(right, fixed_b, rng)
        if filled_a is None or filled_b is None:
            continue
        assert first_outward in core_left and first_outward not in core_right
        core = Core(f"plant-{pair}", a, first, b, second, width)
        return {"bodies": (filled_a, filled_b), "core": core, "word": word, "renaming": chart,
                "planted": (a, side_start, b, other_side, size), "assignment": assignment,
                "fill_proposals": [fills_a, fills_b], "repeat_floor": repeats}
    return None


def construct_case(margins, case, rng):
    order = list(range(len(margins)))
    rng.shuffle(order)
    pair_slots = [tuple(sorted(order[i:i + 2])) for i in (0, 2)]
    positives = list(margins)
    planted = []
    for number, (a, b) in enumerate(pair_slots):
        layout = pair_layout(margins, case, number, a, b, rng)
        if layout is None:
            return None, f"pair_{number}_assignment"
        positives[a], positives[b] = layout["bodies"]
        planted.append(layout)
    for index in order[4:]:
        positives[index], _ = exact_fill(margins[index], {}, rng)
        if positives[index] is None:
            return None, "background_fill"
    negatives = positives.copy()
    removed = planted[case % 2]
    panel = removed["core"].second
    negative_chart = removed["renaming"]
    negatives[panel] = tuple(negative_chart.get(x, x) for x in positives[panel])
    assert sum(a != b for a, b in zip(positives, negatives)) == 1
    assert equality_pattern(positives[panel]) == equality_pattern(negatives[panel])
    for packet in (positives, negatives):
        for actual, reference in zip(packet, margins):
            assert actual[:OPENING] == reference[:OPENING]
            assert Counter(actual) == Counter(reference) and no_doubles(actual)
    return (tuple(positives), tuple(negatives), planted), None


def grade_case(case, positives, negatives, planted):
    rows = tuple(layout["core"] for layout in planted)
    shape = build_geometry(tuple(map(len, positives)), rows, rows)
    positives, negatives = replay_packet(positives), replay_packet(negatives)
    for packet in (positives, negatives):
        ensure_core_patterns(rows, packet)
        audit_geometry(packet, rows, rows, shape)
    p_hits = literal_hits(shape.flank_cells, positives)
    n_hits = literal_hits(shape.flank_cells, negatives)
    positive, spans, _ = score(p_hits)
    negative, negative_spans, _ = score(n_hits)
    selected_truth = []
    for layout in planted:
        a, i, b, j, length = layout["planted"]
        target = {(a, i + k, b, j + k) for k in range(length)}
        assert target <= set(shape.flank_cells)
        selected_truth.append(target <= p_hits)
    ge_pos = ge_neg = 0
    null_counts = Counter()
    seed = 24622026 + case
    for reference in sample_labels(positives, seed, NULL_COUNT):
        hits = literal_hits(shape.flank_cells, reference)
        grade, _, _ = score(hits)
        audit_score(reference, shape.flank_cells, hits, grade)
        null_counts[grade] += 1
        ge_pos += grade >= positive
        ge_neg += grade >= negative
    p_tail = (1 + ge_pos) / (NULL_COUNT + 1)
    n_tail = (1 + ge_neg) / (NULL_COUNT + 1)
    return {"case": case, "generated": True, "null_seed": seed,
            "plants": [{"core": coordinates(row["core"].cell(0)) + [row["core"].length],
                        "planted": coordinates(row["planted"]), "word": row["word"],
                        "repeats": row["repeat_floor"], "assignment": row["assignment"],
                        "fill_proposals": row["fill_proposals"]} for row in planted],
            "positive_score": positive, "positive_runs": [coordinates(run) for run in spans],
            "truth_hits": selected_truth, "positive_tail": p_tail,
            "positive_pass": positive[0] >= 2 and all(selected_truth) and p_tail <= .05,
            "negative_score": negative, "negative_runs": [coordinates(run) for run in negative_spans],
            "negative_tail": n_tail, "negative_pass": negative[0] >= 2 and n_tail <= .05,
            "null_frequency": {str(key): n for key, n in sorted(null_counts.items())}}


def main():
    started = time.monotonic()
    signal.signal(signal.SIGALRM, timeout)
    signal.setitimer(signal.ITIMER_REAL, 900)
    rng = random.Random(24612026)
    receipt = {"cases": [], "generation_seed": 24612026, "declared_count": 24}
    try:
        values, metadata = load_csv()
        margins, count = audit_corpus(values, metadata)
        receipt["triangles_verified"] = count
        for case in range(24):
            generated, reason = construct_case(margins, case, rng)
            report = grade_case(case, *generated) if generated else {"case": case, "generated": False, "reason": reason}
            receipt["cases"].append(report)
    except TimeoutError as error:
        receipt["cap"] = str(error)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        reports = [report for report in receipt["cases"] if report["generated"]]
        receipt.update({"completed_controls": len(reports), "positive_pass": sum(row["positive_pass"] for row in reports),
                        "negative_two_pairs": sum(row["negative_score"][0] >= 2 for row in reports),
                        "negative_pass": sum(row["negative_pass"] for row in reports)})
        write_receipt("margin_controls.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "cases"}))
    print(f"Wall time {time.monotonic() - started:.3f}s")


if __name__ == "__main__":
    main()
