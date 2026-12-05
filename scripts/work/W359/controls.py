"""Seeded full-geometry controls and literal finite-state oracles."""

from itertools import chain, combinations, pairwise, product
from random import Random
from time import process_time

from decision import canonical, complement, independent_cnf, projection, replay_exact
from framing import ANCHOR, LABELS, PHASES, indexed, indexed_scan, uninterrupted
from pysat.solvers import Minisat22

ROLES = {"restart": 359000, "carry": 359100, "negative": 359200}


def build_reads(flat, layout):
    return tuple(tuple(tuple(next(source) for _ in range(width)) for width in widths)
                 for stream, widths in zip(flat, layout, strict=True) for source in [iter(stream)])


def blank(layout):
    return [[None] * sum(widths) for widths in layout]


def complete(flat, rng, distance):
    for panel in flat:
        panel[0] = 66
        for i, current in enumerate(panel):
            if current is None:
                forbidden = set(panel[max(0, i - distance):i + distance + 1])
                panel[i] = rng.choice([g for g in LABELS if g not in forbidden])
        if any(panel[i] in panel[max(0, i - distance):i] for i in range(len(panel))):
            return False
    return set(chain.from_iterable(flat)) == set(LABELS)


def positive(layout, rng, phase, role, frame=indexed, independent=indexed_scan):
    palette = list(LABELS)
    rng.shuffle(palette)
    groups = [palette[:28], palette[28:56], palette[56:]]
    anchored = next(i for i, group in enumerate(groups) if ANCHOR in group)
    groups[0], groups[anchored] = groups[anchored], groups[0]
    chart = {g: c for c, group in enumerate(groups) for g in group}
    flat = blank(layout)
    starts = frame(build_reads(flat, layout), phase)
    row_history = {}
    for panel, rows in enumerate(starts):
        state = rng.randrange(3)
        for row, tape in enumerate(rows):
            if not tape:
                continue
            if role == "restart":
                state = rng.randrange(3)
            path = [state]
            for start, _ in tape:
                next_state = rng.randrange(3) if rng.random() < 0.60 else state
                profile = [c for c in range(3) for _ in range(1 + (state == c) - (next_state == c))]
                rng.shuffle(profile)
                for j, color in enumerate(profile, start):
                    left = flat[panel][j - 1]
                    flat[panel][j] = rng.choice([g for g in groups[color] if g != left])
                state = next_state
                path.append(state)
            row_history[f"{panel}:{row}"] = path
    if not complete(flat, rng, 1):
        return None
    packet = build_reads(flat, layout)
    literal = uninterrupted(independent(packet, phase), "free")
    replay_exact(literal, chart, row_history)
    # A nonperfect triplet identifies both ends of a literal row tape.
    markers = {key: path for key, path in row_history.items() if len(set(path)) > 1}
    discontinuities = sum(
        old in markers and new in markers and row_history[old][-1] != row_history[new][0]
        for old, new in pairwise(row_history) if old.split(":")[0] == new.split(":")[0]
    )
    if role == "restart" and not discontinuities:
        return None
    if role == "carry" and any(row_history[old][-1] != row_history[new][0]
                               for old, new in pairwise(row_history)
                               if old.split(":")[0] == new.split(":")[0]):
        raise ValueError("the carry plant resets unexpectedly")
    return packet, {"chart": chart, "row_states": row_history, "forced_discontinuities": discontinuities}


def negative(layout, rng):
    a, b, c, d, e, f, g, h, i = rng.sample([g for g in LABELS if g != ANCHOR], 9)
    supports = [(ANCHOR, a, b, c), (ANCHOR, d, e, f), (ANCHOR, g, h, i), (a, b, d, g)]
    flat = blank(layout)
    sites = []
    for p, rows in enumerate(indexed(build_reads(flat, layout), 0)):
        for r, tape in enumerate(rows):
            origin = sum(layout[p][:r])
            if tape and tape[0][0] + 14 <= origin + layout[p][r]:
                sites.append((p, r, tape[0][0]))
    sites = sites[:4]
    for (p, _, offset), labels in zip(sites, supports, strict=True):
        order = list(labels)
        rng.shuffle(order)
        flat[p][offset:offset + 14] = (order * 4)[:14]
    if not complete(flat, rng, 2):
        return None
    packet = build_reads(flat, layout)
    for phase in PHASES:
        scanned = indexed_scan(packet, phase)
        triples = [tuple(sorted(word)) for rows in scanned for tape in rows for _, word in tape]
        if len(set(triples)) != len(triples) or any(len(set(word)) != 3 for word in triples):
            return None
        for (p, r, offset), labels in zip(sites, supports, strict=True):
            windows = [word for start, word in scanned[p][r] if offset <= start <= offset + 11]
            assert len(windows) == 4
            stream = list(chain.from_iterable(windows))
            assert set(stream) == set(labels) and all(stream.count(g) == 3 for g in labels)
    return packet, {"obstruction_sites": sites, "supports": supports}


def generate(layout):
    for role, base in ROLES.items():
        for offset in range(12):
            seed = base + offset
            rng = Random(seed)
            phase = offset % 3
            for attempt in range(1, 1025):
                drawn = negative(layout, rng) if role == "negative" else positive(layout, rng, phase, role)
                if drawn is not None:
                    packet, truth = drawn
                    yield seed, role, phase, attempt, packet, truth
                    break
            else:
                raise ValueError(f"conditioning exhausted at seed {seed}")


def enumerate_bits(counts):
    return any(all(count == 1 + before - after for count, before, after in
                   zip(counts, path[:-1], path[1:], strict=True))
               for path in product((0, 1), repeat=len(counts) + 1))


def band(counts):
    cumulative = 0
    offsets = {0}
    for count in counts:
        cumulative += count - 1
        offsets.add(cumulative)
    return max(offsets) - min(offsets) <= 1


def enumerate_one_hot(tapes, chart):
    if set(chart.values()) != {0, 1, 2}:
        return False
    for tape in tapes.values():
        counts = [tuple(sum(chart[g] == c for g in triple) for c in range(3)) for _, triple in tape]
        if not any(all(all(n[c] == 1 + (before == c) - (after == c) for c in range(3))
                       for n, before, after in zip(counts, path[:-1], path[1:], strict=True))
                   for path in product(range(3), repeat=len(tape) + 1)):
            return False
    return True


def tiny():
    time = process_time()
    labels = (0, 1, ANCHOR)
    counts = {"binary_formulas": 0, "binary_memberships": 0, "full_colorings": 0, "framing_checks": 0}
    for length in (3, 6, 9):
        for word in product(labels, repeat=length):
            if any(a == b for a, b in pairwise(word)):
                continue
            positions = range(3, length, 3)
            for ncuts in range(len(positions) + 1):
                for cuts in combinations(positions, ncuts):
                    ends = (0, *cuts, length)
                    packet = (tuple(word[a:b] for a, b in pairwise(ends)),)
                    ind = indexed(packet, 0, 0)
                    assert ind == indexed_scan(packet, 0, 0)
                    for arm in ("free", "carry"):
                        tapes = uninterrupted(ind, arm)
                        clauses, top, flags, _ = projection(tapes, labels)
                        other, rival_top = independent_cnf(tapes, labels)
                        assert top == rival_top and canonical(clauses) == canonical(other)
                        counts["binary_formulas"] += 1
                        with Minisat22(bootstrap_with=clauses) as solver:
                            for bits in product((0, 1), repeat=2):
                                selected = {ANCHOR} | {g for g, bit in zip(labels[:2], bits, strict=True) if bit}
                                fixed = [v if g in selected else -v for g, v in flags.items()]
                                profiles = [[sum(g in selected for g in triple) for _, triple in tape]
                                            for tape in tapes.values()]
                                expected = all(enumerate_bits(profile) for profile in profiles)
                                assert expected == all(band(profile) for profile in profiles)
                                assert solver.solve(assumptions=fixed) == expected
                                counts["binary_memberships"] += 1
                                if length == 9:
                                    continue
                                full, _, split, _ = complement(tapes, selected, labels)
                                with Minisat22(bootstrap_with=full) as full_solver:
                                    for colors in product((1, 2), repeat=len(split)):
                                        chart = {g: 0 for g in selected} | dict(zip(split, colors, strict=True))
                                        fixed = [v if chart[g] == 1 else -v for g, v in split.items()]
                                        assert full_solver.solve(assumptions=fixed) == enumerate_one_hot(tapes, chart)
                                        counts["full_colorings"] += 1
    word = (0, 1, ANCHOR) * 5
    for a in range(len(word) + 1):
        for b in range(a, len(word) + 1):
            packet = ((word[:a], word[a:b], word[b:]),)
            for phase in PHASES:
                for trim in range(len(word) + 1):
                    assert indexed(packet, phase, trim) == indexed_scan(packet, phase, trim)
                    counts["framing_checks"] += 1
    return counts | {"cpu_seconds": process_time() - time}
