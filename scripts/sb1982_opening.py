"""Serialize one-space constraints from the practice ciphertext and equality crib."""

from collections import defaultdict

from ss1981_score import InconsistentOpening, ReaderOffsets, bits, phases, rank_support


def line(values):
    return " ".join(map(str, values)) + "\n"


def coordinates(values):
    values = list(values)
    return line([len(values), *values])


def prefix_bridges(packet):
    n, space = packet["n"], packet["a"] - 1
    if any(x == -2 for row in packet["crib"] for x in row):
        return "0 0\n" + line([0] * n)
    groups = phases(packet)
    try:
        readers = ReaderOffsets(groups, space, n)
    except InconsistentOpening:
        return "1 0\n" + line([0] * n) + "-1 -1\n" * space + "0 0\n0\n"
    by_pair = defaultdict(set)
    for history, after in sorted(groups.items()):
        before = groups.get(history[:-1]) if history else None
        if before is None:
            continue
        clock = history[-1]
        for glyph, cells in before.items():
            x, t = cells[0]
            cx, ox = readers.coords[x]
            for other_glyph, other_cells in after.items():
                y, u = other_cells[0]
                cy, oy = readers.coords[y]
                # Both endpoints are evaluated immediately after the same
                # ordinary advance, on opposite sides of the space move.
                src, dst = (ox + t - clock - 1) % n, (oy + u - clock - 1) % n
                if cx <= cy:
                    by_pair[cx, cy].add((src, dst, int(glyph == other_glyph), 0))
                else:
                    by_pair[cy, cx].add((dst, src, int(glyph == other_glyph), 1))
    selected = [(pair, sorted(factors)) for pair, factors in sorted(by_pair.items())
                if pair[0] == pair[1] or any(factor[2] for factor in factors)]
    scores = rank_support(packet)["log_odds"]
    # Bound the heuristic so an exact overlap has greater influence than
    # one site score. None of the floating-point comparisons can prune.
    scale = max(1.0, *(abs(score) for score in scores))
    rows = [line([len(readers.domains), len(selected)]),
            line([score / scale for score in scores])]
    rows.extend(line(readers.coords.get(x, (-1, -1))) for x in range(space + 1))
    rows.extend(coordinates(domain) for domain in readers.domains)
    for (left, right), factors in selected:
        rows.append(line([left, right, len(factors)]))
        rows.append(coordinates(bits(readers.allowed[left][right])))
        rows.extend(line(factor) for factor in factors)
    return "".join(rows)
