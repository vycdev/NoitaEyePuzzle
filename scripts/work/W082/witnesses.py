"""Certify disjoint source probes for distinguishing the seven fixed laws."""

from bisect import bisect_left
from collections import Counter, defaultdict
from time import perf_counter

import replay
import rivals
import screen


SUPPORTS = tuple(screen.LETTERS) + ("ET", "QZ")
FULL = 7
NO_COVER = 4
LAYOUTS = tuple((b, i) for b in screen.BOUNDARIES for i in range(1, b, 2))


def all_offers(source):
    offers = {condition: defaultdict(dict) for condition in SUPPORTS}
    for start in range(len(source) - 39):
        text = source[start:start + 40]
        for boundary, interior in LAYOUTS:
            gains = dict.fromkeys(text[interior + 1:min(boundary, interior + 5)], 4)
            fourth, fifth = text[boundary + 3], text[boundary + 4]
            gains[fourth] = gains.get(fourth, 0) | 1
            gains[fifth] = gains.get(fifth, 0) | 2
            for name in ("ET", "QZ"):
                gain = gains.get(name[0], 0) | gains.get(name[1], 0)
                if gain:
                    gains[name] = gain
            for name, gain in gains.items():
                offers[name][start].setdefault(gain, (boundary, interior))
    return offers


def occurrence_offers(source, support):
    """Invert each required placement from actual changed-row occurrences."""
    positions = [pos for pos, letter in enumerate(source) if letter in support]
    maximum = len(source) - 40
    marks = defaultdict(int)
    for boundary, interior in LAYOUTS:
        requirements = [(boundary + 3, 1), (boundary + 4, 2)]
        requirements.extend((offset, 4) for offset in range(interior + 1, min(boundary, interior + 5)))
        for offset, obligation in requirements:
            for absolute in positions:
                start = absolute - offset
                if 0 <= start <= maximum:
                    # Packed addresses avoid storing millions of repeated coordinate tuples.
                    marks[(start * 40 + boundary) * 40 + interior] |= obligation
    offers = defaultdict(set)
    for key, gain in marks.items():
        offers[key // 1600].add(gain)
    return dict(offers)


def earliest_chain(offers):
    by_gain = [[] for _ in range(8)]
    for start, available in offers.items():
        for gain in available:
            by_gain[gain].append(start)
    for starts in by_gain:
        starts.sort()
    previous = {0: (0, ())}
    for _ in range(3):
        current = {}
        for covered, (free, chain) in previous.items():
            for gain, starts in enumerate(by_gain):
                combined = covered | gain
                if combined == covered:
                    continue
                step = bisect_left(starts, free)
                if step == len(starts):
                    continue
                start = starts[step]
                finish = start + 40
                if combined not in current or finish < current[combined][0]:
                    current[combined] = (finish, chain + ((start, *offers[start][gain], gain),))
        if FULL in current:
            return current[FULL][1]
        previous = current
    return ()


def independent_minimum(source, offers):
    """Walk every source position backwards, choosing interval or advancing one."""
    starts = len(source) - 39
    suffixes = [[0] + [NO_COVER] * FULL for _ in range(starts + 40)]
    for start in range(starts - 1, -1, -1):
        row = suffixes[start + 1][:]
        for gain in offers.get(start, ()):
            tail = suffixes[start + 40]
            for needed in range(1, 8):
                row[needed] = min(row[needed], 1 + tail[needed & ~gain])
        suffixes[start] = row
    return suffixes[0][FULL]


def charts(support):
    ordinary = {letter: index for index, letter in enumerate(screen.LETTERS)}
    changed = ordinary.copy()
    if len(support) == 1:
        changed[support] = 26
    else:
        x, y = support
        changed[x], changed[y] = changed[y], changed[x]
    assert len(set(changed.values())) == 26 and max(changed.values()) < screen.MARKER
    return ordinary, changed


def replay_probe(text, pair, boundary, interior, law):
    active = rivals.switches(law, interior, boundary)
    data = [pair[pos in active][letter] for pos, letter in enumerate(text)]
    data[interior] = screen.MARKER
    data.insert(boundary, screen.MARKER)
    alternate = [
        screen.MARKER if ix in (interior, boundary) else (
            pair[rivals.replay_state(ix - (ix > boundary), law, interior, boundary)][text[ix - (ix > boundary)]]
        ) for ix in range(41)
    ]
    assert data == alternate
    record = {"printed": data, "plain": text[:interior] + "?" + text[interior + 1:]}
    assert replay.geometry(record) == (interior, boundary)
    assert screen.parse(record) == (data[:boundary] + data[boundary + 1:], boundary, interior)
    return tuple(data[boundary + 1:boundary + 7] + data[interior + 1:min(boundary, interior + 5)])


def verify_chain(source, support, chain, work):
    support_mask = 0
    available = 0
    outlined = defaultdict(list)
    controls = defaultdict(list)
    pair = charts(support)
    for start, boundary, interior, gain in chain:
        assert start >= available
        available = start + 40
        text = source[start:available]
        assert len(text) == 40
        fourth = int(text[boundary + 3] in support)
        fifth = 2 if text[boundary + 4] in support else 0
        inside = 4 if set(text[interior + 1:min(boundary, interior + 5)]).intersection(support) else 0
        assert (fourth | fifth | inside) == gain
        support_mask |= gain
        for law in rivals.LAWS:
            outlined[law].append(replay_probe(text, pair, boundary, interior, law))
            controls[law].append(replay_probe(text, (pair[0], pair[0]), boundary, interior, law))
            work["replayed_fixed_chart_encodings"] += 2
    assert support_mask == FULL
    mismatches = {}
    for law, windows in outlined.items():
        mismatches[law] = sum(a != b for left, right in zip(outlined["four"], windows) for a, b in zip(left, right))
        assert mismatches[law] > 0 if law != "four" else mismatches[law] == 0
        assert controls[law] == controls["four"]
    return mismatches


def run():
    started = perf_counter()
    source = screen.verse()
    primary = all_offers(source)
    work = Counter({"enumerated_layouts": (len(source) - 39) * len(LAYOUTS)})
    details = {}
    for support, menu in primary.items():
        alternative = occurrence_offers(source, support)
        assert {k: set(v) for k, v in menu.items()} == alternative
        work["source_starts_with_nonempty_offers"] += len(menu)
        work["start_mask_pairs_checked"] += sum(len(v) for v in alternative.values())
        chain = earliest_chain(menu)
        minimum = independent_minimum(source, alternative)
        assert (len(chain) or NO_COVER) == minimum
        mismatches = verify_chain(source, support, chain, work) if chain else None
        details[support] = {
            "source_occurrences": sum(source.count(c) for c in support),
            "minimum_disjoint_probes": len(chain) or None, "probes_start_boundary_interior_mask": chain,
            "contradicting_positions_per_true_law": mismatches,
        }
    qualified = details["QZ"]["minimum_disjoint_probes"] is not None
    screen.write(screen.RESULTS / "witnesses.json", {
        "supports": details, "qualified": qualified, "work_replayed": work,
        "runtime_seconds": round(perf_counter() - started, 6), "recipe": "python3 -B scripts/work/W082/witnesses.py",
    })
    print({"minimum": {support: row["minimum_disjoint_probes"] for support, row in details.items()},
           "qualified": qualified, "audited": dict(work)})


if __name__ == "__main__":
    run()
