"""Independent dial oracle using unit turns and literal glyph names."""


def one_tooth(stop, width, direction):
    stop += direction
    if stop == width:
        return 0
    if stop == -1:
        return width - 1
    return stop


def decode(glyphs, inner_ring, direction, initial_outer=None, initial_inner=None):
    """Keep moving after a sentinel so invalid paths can also be audited."""
    width = len(inner_ring)
    outer = width if initial_outer is None else initial_outer
    inner = width - 1 if initial_inner is None else initial_inner
    stops = []
    for glyph in glyphs:
        for _ in range(width):
            outer = one_tooth(outer, width + 1, direction)
            inner = one_tooth(inner, width, direction)
            if inner_ring[inner] == glyph:
                stops.append(outer)
                break
        else:
            raise ValueError(f"Absent glyph {glyph}")
    return stops


def encode(plaintext, inner_ring, direction):
    width = len(inner_ring)
    outer, inner = width, width - 1
    emitted = []
    for stop in plaintext:
        if not 0 <= stop < width or stop == outer:
            raise ValueError(f"Illegal source stop {stop}")
        while outer != stop:
            outer = one_tooth(outer, width + 1, direction)
            inner = one_tooth(inner, width, direction)
        emitted.append(inner_ring[inner])
    return emitted


def cumulative_steps(glyphs, inner_ring, direction):
    """Oracle for the phase-free test, only turning the short hand."""
    ring = list(inner_ring)
    index = ring.index(glyphs[0])
    steps = 0
    readings = [0]
    for glyph in glyphs[1:]:
        index = one_tooth(index, len(ring), direction)
        steps += 1
        while ring[index] != glyph:
            index = one_tooth(index, len(ring), direction)
            steps += 1
        readings.append(steps)
    return readings
