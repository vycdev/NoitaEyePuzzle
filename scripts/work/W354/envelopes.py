"""Unwrapped phase envelopes with physical endpoint contradiction certificates."""


def width(envelope):
    return envelope[1][0] - envelope[0][0] + 1 if envelope else 0


def envelopes(tapes, period):
    panels = []
    for panel, tape in enumerate(tapes):
        phases = [[] for _ in range(period)]
        for position, rank in enumerate(tape, 1):
            phases[(position - 1) % period].append((rank, panel, position))
        panels.append(tuple((min(cells), max(cells)) if cells else None
                            for cells in phases))
    return tuple(panels)


def merge(left, right):
    if left is None:
        return right
    if right is None:
        return left
    return min(left[0], right[0]), max(left[1], right[1])


def decide(panels, cap, common=False):
    """Return one fitting tuple or the prefix partition proving rejection."""
    period = len(panels[0])
    proof = []

    def visit(prefix, current):
        panel = len(prefix)
        if panel == len(panels):
            return prefix, current
        starts = (0,) if common or panel == 0 else range(period)
        for start in starts:
            branch = prefix + (start,)
            shifted = panels[panel][-start:] + panels[panel][:-start] if start else panels[panel]
            merged = tuple(merge(a, b) for a, b in zip(current, shifted))
            for phase, limits in enumerate(merged):
                if width(limits) > cap:
                    proof.append((branch, phase, limits[0], limits[1]))
                    break
            else:
                witness = visit(branch, merged)
                if witness is not None:
                    return witness
        return None

    witness = visit((), (None,) * period)
    if witness is not None:
        return {"starts": witness[0], "phases": witness[1]}
    return {"proof": proof}


def exact_minimum(panels, palette_size, common=False):
    """Bracket the width with monotone threshold decisions."""
    lower = max(width(phase) for panel in panels for phase in panel)
    upper = palette_size
    while lower < upper:
        cap = (lower + upper) // 2
        if "starts" in decide(panels, cap, common):
            upper = cap
        else:
            lower = cap + 1
    return lower
