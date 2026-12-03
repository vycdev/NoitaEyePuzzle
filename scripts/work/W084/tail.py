"""Tail provenance and a within-packet renaming control for W084."""
from __future__ import annotations

import json
import random

import replay
import slots


def tail_coordinates(record, bodies):
    charts = []
    for body, (_, placements) in zip(bodies, record["trace"]):
        chart = [None] * sum(slots.WIDTHS)
        for start, bank_index in placements:
            assert start == len(chart)
            width = len(record["tail_bank"][bank_index])
            chart.extend((bank_index, i) for i in range(min(width, len(body) - start)))
        assert len(chart) == len(body)
        charts.append(chart)
    return charts


def renamed_packet(record, bodies, rng, cap=1024):
    prefix = sum(slots.WIDTHS)
    alphabet = set(range(slots.GLYPHS))
    for attempt in range(1, cap + 1):
        renamed = []
        for body in bodies:
            fixed = body[prefix - 1]
            movable = sorted(alphabet - {fixed})
            order = movable[:]
            rng.shuffle(order)
            table = bytearray(range(slots.GLYPHS))
            for x, y in zip(movable, order):
                table[x] = y
            renamed.append(body[:prefix] + body[prefix:].translate(
                bytes(table) + bytes(range(slots.GLYPHS, 256))))
        if slots.inventory(record["head"], renamed) == slots.GLYPHS:
            return renamed, attempt
    return None, cap


def zero_literal(left, right):
    return not any(x == y for x, y in zip(left, right))


def tails_scan(bodies, charts=None):
    raw_pairs = set()
    zeros = dict()
    anchored = set()
    for i, j, s, t, n in slots.matching_windows(bodies):
        pair = (i, j)
        raw_pairs.add(pair)
        # Once the stronger form is witnessed, later witnesses cannot change
        # any reported pair classification.
        if pair in anchored or (charts is None and pair in zeros):
            continue
        if not zero_literal(bodies[i][s:s + n], bodies[j][t:t + n]):
            continue
        zeros.setdefault(pair, (s, t, n))
        if charts is not None and any(x == y for x, y in zip(
                charts[i][s:s + n], charts[j][t:t + n])):
            anchored.add(pair)
    return raw_pairs, zeros, anchored


def diagonal_zero_pairs(bodies):
    """Reuse the maximal-bijection scan, then split at literal agreements."""
    tails = {i: body[slots.TAIL_START:] for i, body in enumerate(bodies)}
    out = set()
    for i, s, end, j, t, _, _, _ in replay.fast_scan(tails, 2, False):
        if s == t or end - s < slots.MIN_WINDOW or (i, j) in out:
            continue
        offset = t - s
        cuts = [p for p in range(s, end) if tails[i][p] == tails[j][p + offset]]
        for lo, hi in zip([s] + [p + 1 for p in cuts], cuts + [end]):
            for left in range(lo, hi - slots.MIN_WINDOW + 1):
                word = tails[i][left:min(left + slots.MAX_WINDOW, hi)]
                if replay.repeat_labels(word) >= 2:
                    out.add((i, j))
                    break
            if (i, j) in out:
                break
    return out


def sentinel():
    copied = replay.sentinel(34, (28, 39))
    same = [copied[0], bytes((v - 13) % 83 for v in copied[1])]
    raw, zeros, _ = tails_scan(same)
    assert raw == {(0, 1)} and zeros == {} and diagonal_zero_pairs(same) == set()
    raw, zeros, _ = tails_scan(copied)
    assert raw == set(zeros) == diagonal_zero_pairs(copied) == {(0, 1)}
    assert zeros[0, 1] == (28, 39, 34)
    return 2


def row(proposal, pairs, zeros, anchored, attempts=None):
    return {"proposal": proposal, "coarse": len(pairs), "zero_pairs": len(zeros),
            "zero_and_aligned_bank_position_pairs": len(anchored),
            "rerender_attempts": attempts,
            "first_zero_witnesses": [[i, j, *seen] for (i, j), seen in sorted(zeros.items())]}


def validate(parent, child):
    assert [len(body) for body in child] == list(slots.LENGTHS)
    assert slots.inventory(parent["head"], child) == slots.GLYPHS
    width = sum(slots.WIDTHS)
    for old, new in zip(parent["bodies"], child):
        assert old[:width] == list(new[:width])
        assert all(x != y for x, y in zip(new[width - 1:], new[width:]))
        assert replay.equal_kernel(old[width:], new[width:])


def validate_witnesses(bodies, zeros):
    for (i, j), (s, t, n) in zeros.items():
        left, right = bodies[i][s:s + n], bodies[j][t:t + n]
        assert s != t and s >= 28 and t >= 28 and 25 <= n <= 34
        assert replay.equal_kernel(left, right) and replay.repeat_labels(left) >= 2
        assert zero_literal(left, right)


def main():
    checks = sentinel()
    scores = {"correlated": [], "rerendered": [], "prefix_matched": []}
    audits = {k: 0 for k in scores}
    data = slots.load_packets("followups")
    base_scores = json.loads((slots.RESULTS / "followups.json").read_text())["scores"]
    coarse = {arm: {row["proposal"]: {(i, j) for i, j, _ in row["pair_witnesses"]}
                    for row in base_scores[arm]} for arm in data}
    rng = random.Random(840301)
    rerender_output = []
    caps = []
    for arm in ("correlated", "prefix_matched"):
        for time_index, record in enumerate(data[arm]):
            proposal = record["proposal"]
            bodies = [bytes(body) for body in record["bodies"]]
            charts = tail_coordinates(record, bodies) if arm == "correlated" else None
            pairs, zeros, anchored = tails_scan(bodies, charts)
            validate_witnesses(bodies, zeros)
            assert pairs == coarse[arm][proposal] and not anchored
            if time_index < 16:
                assert diagonal_zero_pairs(bodies) == set(zeros)
                audits[arm] += 1
            scores[arm].append(row(proposal, pairs, zeros, anchored))
            if arm == "prefix_matched":
                continue

            renamed, attempts = renamed_packet(record, bodies, rng)
            if renamed is None:
                caps.append(proposal)
                continue
            validate(record, renamed)
            news, new_zeros, new_anchored = tails_scan(renamed, charts)
            validate_witnesses(renamed, new_zeros)
            assert news == pairs
            if time_index < 16:
                assert diagonal_zero_pairs(renamed) == set(new_zeros)
                audits["rerendered"] += 1
            scores["rerendered"].append(row(proposal, news, new_zeros, new_anchored, attempts))
            rerender_output.append(slots.packet_record(proposal, record["head"], renamed))

    summary = {}
    for arm, rows in scores.items():
        summary[arm] = {
            "packets": len(rows),
            "at_least_three_zero_pairs": sum(r["zero_pairs"] >= 3 for r in rows),
            "at_least_seven_zero_pairs": sum(r["zero_pairs"] >= 7 for r in rows),
            "zero_pair_histogram": slots.histogram(r["zero_pairs"] for r in rows),
            "zero_pair_detections": sum(r["zero_pairs"] for r in rows),
            "aligned_bank_zero_pairs": sum(r["zero_and_aligned_bank_position_pairs"] for r in rows),
            "rerender_attempts": sum(r["rerender_attempts"] or 0 for r in rows),
        }
    sealed = slots.seal_packets("rerendered", rerender_output)
    receipt = {"seed": 840301, "rerender_caps": caps, "sentinels": checks, "summary": summary,
               "independent_pair_classifications": {k: v * 36 for k, v in audits.items()},
               "packets": sealed, "scores": scores}
    (slots.RESULTS / "tail.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n")
    print(json.dumps({k: v for k, v in receipt.items() if k != "scores"}, indent=2))


if __name__ == "__main__":
    main()
